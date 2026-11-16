# Finite Fibonacci spin bilayer SOS

Updated 2026-11-16.

## Result card
- Phase: explanatory proof prepared for the 1e-8 total-energy target on 3x4. The 3x3 interval is established. The 4x4 accuracy target is deferred.
- PROVED, independent specialist review pending (C14). The complete-system SOS on the periodic 3x3 physical bilayer at lambda=1 gives E0 ≥ −29.449753256776. The trial Rayleigh quotient also gives E0 ≤ −29.449753241736711 (rounded up). The exact physical interval width is below 1.5040e-8.
- NUMERICAL comparator (C3). The retained ED total energy is −29.449753241745466 with lowest-state residual 9.31e-9. Its difference from the certified lower endpoint is 1.5030534e-8. The 1e-4 and 1e-6 targets are met on this stronger global level.
- PROVED (C13). Arbitrary Hermitian shared-row and six-spin layer multipliers on the previous local level have optimum at most −29.45013730815144, rounded up. That level misses the ED energy by at least 0.00038406640597596.
- PROVED, independent specialist review pending (C15). The absolute total energies on the 3x4 and 4x4 physical tori lie in [−52.993011925, −45.842265259] and [−73.013704758, −61.526274019] respectively, rounded outwards.
- PROVED (C16). Each torus has nine nonzero interlayer Fourier modes. The largest complete A-layer multiplicities resolved by total spin and translation are 21,554 and 3,165,696 respectively.

- PROVED, independent specialist review pending (C22). On the periodic 3x4 torus, −47.8768295235574 ≤ E₀/J_ref ≤ −47.8768295221328. The certified total-energy width is 1.4246e-9. C19 excludes competing sectors and C21 gives the in-sector second-level bound.
- PROVED (C18). At α = 3/176 the sum of the separate minima of the reference and the interlayer square remainder is at most −49.144599386 rounded up. This ceiling is restricted to this separation and does not bound the coupled physical energy from above.

## Since last card
Four physical trial refinements and a blockwise centered Rayleigh audit tighten the prior 3x4 width of 0.0000567853 to 1.4246e-9.

## Active gap
The requested absolute total-energy accuracy of 1e-8 on 3x4 is achieved. Independent specialist review of the proof remains pending. No external 3x4 ED enters the certificate.

## Last attempts
The full residual norms were 0.003272763, 0.0005444513, 0.0001355686, 0.00004738273 and 0.00001425391. On the final trial, the independently evaluated variance is bounded by 2.32820e-10. The certified real centered numerator has absolute error less than 1.311e-10. Bounding the same numerator with the previous coarse action budget would have left an uncertainty above the target.

## Next action
Await collaborator confirmation of C14 and C22 using reviews/C14-C22-publication-contract.md and journal/publication-check-20261116.md. Fresh publication replays reproduce both intervals. The 4x4 computation remains deferred.

## Budget
The central physical space has 6,394,017,436 coordinates. The three complete strip frames have dimension 10,092. The −7.9 deficit gives at most 3,198 columns per short momentum and 753 per spin and momentum. The focused −7.4 count has a largest spin block of dimension 1,488. The 3x4 A layer has 1,703,636 central states and the complete B central layer has 924. The full physical zero-momentum singlet has dimension 14,011,136. The refined search used up to 2,704 A columns and ended with 923 Schmidt columns. It took 631.58 seconds and 24,415,862,784 peak resident bytes. The first 1e-8 certificate evaluation took 169.77 seconds and 17,097,605,120 peak resident bytes.

## Pointers
- deliverable: RESULTS.md
- deliverable-max-lines: 150
- ledger: LEDGER.md
