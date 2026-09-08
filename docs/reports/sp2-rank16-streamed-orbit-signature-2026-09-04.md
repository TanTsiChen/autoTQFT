# Rank-16 SP2 streamed orbit signature

Date: 2026-09-04

## Outcome

Task `T-SP2-R16-PERF3` is accepted at exact code commit
`acba2fbf867a5f495ecfc50c4ae2118255a89561`. It changes only the private
`ScalarIdentity` orbit-minimum implementation. Exact identity bytes, the
identity format, the independent validator, and every scientific authority
boundary remain unchanged.

On the two preregistered complete pointed `Z/4 x Z/4` members, elapsed time
falls by 25.3--30.8 percent and peak RSS falls by 37.7--40.2 percent relative
to the optimized single-member baselines. Both candidate kernels are
byte-identical to those baselines and all runs record zero swaps.

## Exact method

The previous implementation materialized every relabelled signature and
serialized the full common saturated-kernel basis for each of the 96
based-ring automorphisms. The accepted implementation:

1. computes support once in linear time and binds it to a compact immutable
   binary key;
2. streams non-identity relabellings instead of retaining their dictionaries
   and signatures;
3. retains only the lexicographically least exact invariant-vector encoding
   for each support layout; and
4. serializes the full support pattern and saturated-kernel basis once per
   distinct layout before the final full-signature comparison.

This preserves the former minimum exactly. Within one support group, the
fixed exponent matrix and deterministic saturated row-Hermite rule fix every
document field except `invariant_vector`; canonical JSON sorts that field
first. Across different support groups, the implementation still compares
the complete canonical signature strings. The identity automorphism is
omitted only from the relabelled stream because the separately retained
`own` candidate is exactly the same point.

The implementation removes the two dictionary-materializing relabel helpers.
The code and focused test diff adds 105 lines and removes 57, a net 48 lines;
33 of the additions are an exact former-definition differential covering
same-support and distinct-support candidates.

## Fixed rank-16 differential

| Member | Optimized baseline | Streamed candidate | Time change | Baseline RSS | Candidate RSS | RSS change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `p11-q0` | 1,029.39 s | 768.65 s | -25.3% | 15,603,040,256 B | 9,330,507,776 B | -40.2% |
| `p13-q0` | 1,089.24 s | 754.20 s | -30.8% | 15,709,208,576 B | 9,781,018,624 B | -37.7% |

The p13 timestamped run further localizes the remaining cost:

| Stage | Streamed p13 | Prior PERF2 p13 |
| --- | ---: | ---: |
| canonical orbit context | 134.38 s | not separately comparable |
| F character lattice | 94.59 s | 288.88 s |
| joint F/R character lattice | 224.05 s | 395.63 s |
| gap before SP2 mint | 3.84 s | not measured |
| SP2 envelope mint | 287.63 s | not measured |

The 67 MB representation and final SP2 canonicalization/hash are now the
largest exposed residual cost. They are not changed here. Any representation
or mint optimization is a separate proposition and requires the same exact
byte and independent-validation discipline.

## Exact outputs and validation

- p11: 67,564,063 bytes, SHA-256
  `bcc55e79c49c3bd956ac2a6cf2361dd8556f6331a893fbc59ac2d24aced5d719`;
- p13: 67,546,229 bytes, SHA-256
  `315de5f3685395dc9109514546d718efeb08f99b43b3ff9c23214d11d67690e2`;
- p13 independent Python replay: F rank 3,165, joint rank 3,390, and
  `SP2-sha256-d4bf8e92efc949cc6f4736c9f66cbaf4ca63df2be2a38f425e2599e171a8f2f1`;
  141.19 seconds, 1,377,648,640 bytes peak RSS, zero swaps; and
- exact clean-safe-copy development gate: PASS in 221.60 seconds with
  2,702,147,584 bytes peak RSS and zero swaps.

The p11, p13, independent-validation, full-gate, and byte-differential log
SHA-256 values are respectively
`451ef663239a82dd955beac7780e3f5ff68b224798a3f0999ba374e70a8721f0`,
`c147082e8bc8cf50bd3ddccd5e452d3d2347dcd4995d79d933bed2c4456436e9`,
`0894defb8e529440e5c884a1ad3d0abb37a8a50cca3add1b3f13f1acebcfbd14`,
`f377da71a5539b3e67681eac86bbd54d179636fd6931019627aebba30c282895`,
and
`39652420f765acd4ded46bb9fe0d330a5a374d21113aba9a484d7b45ea05bb79`.

Focused scalar, retained Spine, independent Python identity, and five-family
finite-symmetry controls also pass. The task ledger closes the experiment at
sequence 1091.

## Scientific and repository boundary

This makes the generic rank-16 identity computation materially better, but a
12.6-minute, roughly 9.8 GB, 67 MB-per-member identity remains unsuitable as
an automatic 28-orbit rapid-search campaign. `Z/4 x Z/4` therefore stays out
of live profiles and campaigns.

The next bounded work returns to repository contraction before selecting the
next proposal experiment. A whole-consumer audit should examine the duplicate
claim-scoped causal-survivor/`Spine` identity route against the live
Python-controlled `ScalarIdentity` route. No deletion or second optimization
copy follows without fixed-output non-weakening evidence. A later SP2-mint
optimization is justified only by a named scientific consumer.

A fresh inventory recount also corrects the P1-R114 total from the previously
documented 285,911 to 285,973 physical source lines at `cd3f789a`. The current
tree adds a net 48 lines and therefore contains 689 executable sources and
286,021 lines: 62 live-core/16,544 lines and 627 claim-scoped/269,477 lines.

No category, equivalence, novelty, exhaustion, admission, release, writer,
product, resume, campaign, or other scientific authority follows from this
performance result.
