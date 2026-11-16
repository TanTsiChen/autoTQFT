# Claims submitted for collaborator confirmation

The subject is the spin-(3/2,1/2) Fibonacci plaquette bilayer at lambda=1 with identity-periodic boundaries in both lattice directions.
Each rung has all eight physical states, without imposed physical charges.
Energies are absolute total energies divided by J_ref.
The 3x3 Hamiltonian and conditions are `../input/model.json` and `../input/physical_conditions.json`.
The 3x4 Hamiltonian is `../evidence/3x4-model.json` with the same conditions.
Their sole model-file difference is the second period.

The proposed 3x3 global physical enclosure is

    -29.449753256776 <= E0/J_ref <= -29.449753241736711.

The exact Rayleigh upper endpoint makes the interval narrower than 1.5040e-8.
The numerical ED comparator is separate from both certified endpoints.

The proposed 3x4 global physical enclosure is

    -47.8768295235574 <= E0/J_ref <= -47.8768295221328.

Its rational width is 7123/5000000000000, or 1.4246e-9.
The sector restriction must follow from the all-sector comparison, not from a presumed ground-state quantum number.
No external 3x4 ED result is used.

Both bounds use the complete finite operator algebra, so their SOS squares may act on every rung.
The scientific claim includes the validity of the complete spectral count, the physical trial and the directed arithmetic allowances under the stated binary64 and exact-integer model.
A solver objective or a small residual alone does not establish it.
No claim concerns scalable local SOS, thermodynamic extrapolation, a topological phase, or an excitation gap.
Independent specialist review has not yet been completed.
