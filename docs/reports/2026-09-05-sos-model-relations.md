# Fixed-number relations and occupation positivity in small-model SOS

Historical experiment, 2026-09-05. The SOS source snapshot is `7114f70d`;
the scientific contract is
[SDP ground-energy evidence](../design/sdp-ground-energy-evidence-candidate.md).
This report concerns the eight fixed-number small-model rows below, not a
hierarchy-convergence claim, full N-representability, or a database release.
No 4x4 honeycomb calculation was launched.

## What changes the relaxation

U(1) averaging separates Gram matrices by charge. If the operator space is
unchanged and charge-closed, this reduces cost without strengthening the
mathematical bound. The following additions actually restrict the relaxation:

- For `C = Nhat - N0`, include the exact sector identities `C = 0` and
  `C Z_i = 0` for every counted site. Since `n_i = (I - Z_i)/2`, they imply
  `C n_i = 0`, `sum(j != i) <n_i n_j> = (N0 - 1) <n_i>`, and `<C^2> = 0`.
  These Hermitian operators annihilate the entire declared sector; only
  `[H, C] = 0` is needed for its invariance. In particular, it is unnecessary
  and generally false that every `C Z_i` commutes with `H`.
- Include an independent Gram block `{I, Z_i, Z_j, Z_i Z_j}` for every
  unordered site pair. It spans the four occupation projectors; their
  idempotence and SOS positivity prohibit negative pair probabilities.
  Pairs without Hamiltonian bonds are included as well.
- Keep hard-core boson and fermion algebras distinct. The fermion route uses
  the actual Jordan-Wigner images of `c_i` and `c_i^dagger`, with the CAR
  signs, plus the occupation blocks. Charged operator blocks are retained:
  their squares conserve number. This is a finite charge-graded relaxation,
  not the complete fermionic algebra or the full D/Q/G conditions.

The exact-repair implementation preserves separate positive cones when
different occupation blocks repeat the same Pauli words. The verifier checks
the full operator identity and exact PSD, not the floating solver status.
Old problem documents omit the optional localization flag and retain their
original interpretation.

## Results and numerical controls

The retained run is `sos-model-relations-7114f70d-20260905`. It runs the eight
rows sequentially with `--sos-only --denominator-limit 10000000`; its result
manifest is `sos_dmrg_comparison_results.json`. Each entry names the retained
problem, certificate and receipt, their canonical SHA-256 hashes, the exact
Hamiltonian ID, scope, solver objective and repair loss. Solver selection is
CLARABEL for the smaller cones and SCS for the larger ones, with the existing
50,000-iteration operational stop. These controls are not proof assumptions.
All eight rows completed with certified lower bounds. All 24 retained
document hashes were checked after reopening. The final manifest SHA-256 is
`4fad9f50241236a18b9266f1903a96e01b7509e07ed2a8689f3a3f9d45168275`.

The old SOS comparison uses `symmetry-sos-small-84faae48-20260905`, except
Heisenberg 3x3, which uses the already-strengthened weight-two run
`symmetry-sos-stronger-ca7707da-20260905/heisenberg-3x3`. ED and DMRG are
historical numerical references for identical Hamiltonian IDs. For
Heisenberg, SU(2) symmetry justifies using the minimal-|Sz| sector for the
global ground energy; the other rows retain exactly the old number sector.
ED and DMRG are not exact certificates.

| Model | Size | Old certified SOS | New certified SOS | New numerical objective | ED / converged DMRG |
|---|---|---:|---:|---:|---:|
| Heisenberg | 2x2 | -1.715719590 | -1.715261884 | -1.715250419 | -1.715250437 |
| Heisenberg | 2x3 | -2.655741509 | -2.656068032 | -2.655029624 | -2.655030827 |
| Heisenberg | 3x3 | -3.510041777 | -3.502999433 | -3.500914477 | -3.326233142 |
| Checkerboard hard-core boson | 2x2 | -2.003925470 | -2.000116951 | -2.000000020 | -2.000000000 |
| Checkerboard hard-core boson | 4x2 | -28.168183547 | -4.168155498 | -4.168043078 | -4.090177876 |
| Honeycomb spinless fermion | 3x2 | -6.795607525 | -4.796067103 | -4.795497552 | -4.780578464 |
| Honeycomb hard-core boson | 2x2 | -4.746411895 | -4.759138831 | -4.740017151 | -4.743282526 |
| Honeycomb hard-core boson | 3x2 | -7.193344250 | -7.193568384 | -7.193246893 | -7.163805363 |

The Heisenberg 2x3 repaired certificate is slightly worse than the old one:
a stronger mathematical relaxation does not guarantee that a particular
floating proposal and rational repair will produce a better certificate.
The old certificate remains valid and is the preferred bound for that row.

Honeycomb bosons in this comparison have `V1=0`. At 3x2 the added occupation
constraints did not improve the numerical optimum and slightly worsened the
repaired bound. At 2x2 the localized weight-two solver objective lies above
ED and must not be used as a lower bound; exact repair pays `0.0191216313`,
producing the valid but weaker certificate in the table.

A follow-up from the same frozen source used only the smaller occupation-pair
level for honeycomb 2x2, with denominator `100000000`. The separate run
`sos-model-relations-honey2-pairs-7114f70d-20260905` gave numerical objective
`-4.744922386854737` and certified bound `-4.74494821838`, in about five
seconds (31 blocks, largest dimension 9). This is the selected new bound for
that row: better than the previous certificate, though not mathematically
tighter than the weight-two optimum. Defaults therefore select these small
blocks at eight honeycomb sites and retain charge weight one above eight
sites for this `V1=0` profile. The stronger hierarchy remains explicitly
selectable. This default adjustment does not change either frozen run.
The follow-up manifest SHA-256 is
`9d006a8cac741aac8f0299ad2610e8142a4a5611b501e4bd97f352ef030202e4`;
its three retained files were hash-checked and its certificate was reopened
and exactly replayed, reproducing the retained receipt. That replay verifies
persistence with the same verifier, not algorithmic independence.

## What explains the improvement, and what remains

For checkerboard 4x2, a controlled diagnostic adding only the number
localizers to the old weight-one space gave numerical objective
`-28.168043096`, essentially the old `-28.168043496`. Adding occupation-pair
blocks as well gave `-4.168043078`. Thus the large gain cannot be attributed
to enforcing zero number variance alone. Pair-probability positivity removes
the ability of the weak relaxation to make the repulsive density terms
spuriously favorable. This diagnostic is numerical, whereas the table's
lower bounds have exact certificates.

The checkerboard certified gap falls from `24.078005671` to `0.077977622`.
The fermion gap falls from `2.015029061` to `0.015488640`.
Heisenberg 3x3 still has gap `0.176766291`: its finite, low-degree relaxation
is not tight. That case has periodic boundaries and frustrated odd loops;
the present calculation neither removes its higher-order consistency gap nor
proves that frustration alone determines the gap. No unproved total-spin
value or ED-derived constraint is imposed. TFIM already uses Z2 rather than
U(1); its previous results were not rerun or reclassified here.

## Independent checkerboard reference and validation

Checkerboard 4x2 has 16 sites but only two particles, so its number sector has
dimension `binomial(16, 2) = 120`. Direct occupation-basis reconstruction from
the contract tables and a separately formed Pauli-sector matrix agree within
`1.12e-16`. Their numerical ground energies are `-4.090177876380009` and
`-4.090177876380007`; historical chi=128 DMRG is `-4.090177876379997`.
The Hamiltonian ID is
`exact-pauli-hamiltonian-sha256-a941278ea39d8bf3117f41ffbd79139086d63ce484af53e320c13a7220dd4a88`.
The focused regression `check_checkerboard_4x2_two_particle_sector` retains
this construction without forming the full 65,536-dimensional matrix.

Validation includes the complete core SDP and numerical-backend test scripts,
independent model reconstruction tests, every state of the four-site
localizer controls at every filling, hard-core and true-CAR occupation
positivity controls, schema/tamper rejection, and a simulated solver failure.
The comparison CLI now exits unsuccessfully when a requested SOS row remains
uncertified, while preserving its diagnostic result. Source lifecycle,
development-entry inventory and validation-policy structural checks pass.
These checks establish only their declared candidate-level propositions.
