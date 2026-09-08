# Rank-16 SP2 producer saturation performance differential

Date: 2026-09-04

## Outcome

The fixed pointed `Z/4 x Z/4` rank-16 identity workload now completes in
1,029.39 seconds instead of 3,994.72 seconds, a 3.88-fold speedup and a
74.2-percent reduction in elapsed time. The candidate emits the exact same
67,564,063 bytes, kernel SHA-256
`bcc55e79c49c3bd956ac2a6cf2361dd8556f6331a893fbc59ac2d24aced5d719`,
and SP2
`SP2-sha256-eb733d5ed4fed082c863c6a2775750158b0ecf76e0594b6a1b375327afc1ee66`
as the baseline.

This is a time improvement only. Peak RSS increased from 14,411,464,704 to
15,603,040,256 bytes, or 8.3 percent, while both runs recorded zero swaps.
The large dense representation and memory cost remain open, so this result
does not make the 28-orbit stratum a rapid campaign.

## Fixed proposition

Task `T-SP2-R16-PERF1` was preregistered at commit
`9cbad53512b4c37637135f36e75ef697990ef76e`. It changed only the producer of
the canonical saturated integer left kernel in
`CanonicalGaugeLattice.jl`; the public full validator, identity format,
canonical row-Hermite bytes, SP2 semantics, Python independent validator,
saved complete `N/F/R` spec, and every authority boundary were fixed.

The previous producer performed these operations in sequence:

1. ask the pinned Nemo/AbstractAlgebra kernel operation for a left-kernel
   basis over `ZZ`;
2. canonicalize that basis by row Hermite normal form; and
3. immediately run a dense Smith normal form over the resulting basis solely
   to prove saturation again.

The pinned AbstractAlgebra contract states that over a principal ideal domain
the returned rows are a basis of the respective kernel. Since `ZZ` is a PID
and row-Hermite canonicalization uses unimodular row operations, the
just-produced canonical basis remains the complete saturated integer kernel.
Candidate commit `fc1a8c443388dc1115a52b97d0d5848edfe3e1b8` therefore retains
exact shape, rank, row-Hermite, annihilation, and independence checks on the
producer result without replaying Smith form there.

This does not weaken acceptance of supplied data. The public
`validate_canonical_saturated_left_kernel` entry still runs the explicit
Smith-form saturation check, and `canonicalize_saturated_left_kernel` still
crosses that full validator. Existing nonsaturated and non-Hermite mutations
continue to fail.

## Differential evidence

| Measurement | Baseline | Candidate |
| --- | ---: | ---: |
| elapsed time | 3,994.72 s | 1,029.39 s |
| peak RSS | 14,411,464,704 B | 15,603,040,256 B |
| swaps | 0 | 0 |
| kernel bytes | 67,564,063 | 67,564,063 |
| kernel SHA-256 | `bcc55e79...d719` | `bcc55e79...d719` |
| SP2 | `SP2-sha256-eb733d...1ee66` | `SP2-sha256-eb733d...1ee66` |

The candidate transcript SHA-256 is
`6dd93a2b4a0d195ffb7e5b64a927e4709f55639b208f9ad4cad9829757a83f75`.
The saved candidate and baseline kernels also pass a direct byte comparison.
The stage transcript shows both F and joint character lattices returning
without the former producer-side Smith replay; the identity envelope then
closes normally.

The existing Python implementation independently validated the candidate
file and recovered the same SP2 in 142.76 seconds with 2,897,543,168 bytes
peak RSS and zero swaps. Its transcript SHA-256 is
`28ca3a3b34dfb7249ca86c1d49c32de8d632a8bc6bb6e3c424916a021ecf26cb`.

## Controls and promotion decision

The focused Julia identity controls passed, including exact fixture IDs and
nonsaturated/non-Hermite mutations. The Python identity-v2 controls, pointed
quadratic controls, and the five-family real finite-symmetry production
vertical also passed. Finally, the exact clean safe-copy development gate at
candidate commit `fc1a8c44` passed in 218.79 seconds with 2,821,177,344 bytes
peak RSS and zero swaps. Its transcript SHA-256 is
`342066957e5fd2db3bdeb6cd9aa87ce5c4031d5b95fca5007d3b0f980e188c39`.

The candidate is therefore retained as an exact, independently replayed time
optimization. It does not satisfy a memory-improvement claim, change any
identity, or authorize a `Z/4 x Z/4` campaign.

## Next boundary

The next performance unit should remain on a fixed exact workload and avoid
changing the identity format casually. For a finite stratum, the character
lattice depends on the canonical based ring and support pattern rather than on
the individual nonzero `F/R` values. Reusing one validated canonical lattice
across members with the same exact key is therefore the first bounded
candidate to evaluate; promotion would still require byte-identical kernels
and SP2 values, independent replay, and measured time/RSS improvement.

A separate representation audit found that the current envelope embeds the
same roughly 21.4 MB F-signature in both the fusion parent and braided subject,
beside a roughly 24.6 MB joint signature. Removing that duplication would
change canonical bytes and IDs and is not part of this optimization. It needs
an explicit identity-version and migration proposition before implementation.

No proposal, category, equivalence class, novelty, exhaustion, admission,
release, writer, product, resume, or campaign authority follows from this
performance differential.
