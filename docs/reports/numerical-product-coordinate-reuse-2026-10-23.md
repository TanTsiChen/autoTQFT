# Reusing integer coordinates in matrix-free ED

Issue: [#503](https://github.com/TanTsiChen/autoTQFT/issues/503).
Implementation baseline: `1e3790a83b82372687ba92a89fed884c5d0d18d2`.
The affected numerical source is unchanged from the producing research revision
`50ae45a9790c51d61b552b65d28f4f81f232db31`.

## Observed cause and change

Fresh general-role research on testset2/207 measured the public compiled action
and developed a faster experimental action. That script used a specific local
occupation cap and an ambient-space bitset. The transferable cause was repeated
integer-coordinate work in `product_rows.py`, which is used inside every native
eigensolver application.

The shared change decodes each distinct local digit once per output row and
narrows the existing NumPy binary search with a coarse directory. The directory
contains at most 65,537 int64 entries (524,296 bytes), independent of the ambient
Hilbert dimension. Local digits occupy worker-local scratch space, not a
support-by-sites array. The upper endpoint is the support length, avoiding an
overflow at the largest int64 coordinate.

Existing owners still establish complete conserved support, local row products,
fermionic signs and momentum coordinates. Floating-point operations and their
term order are unchanged; arithmetic remains float64/complex128. Binary
fixed-population ranking and the optional NumPy fallback remain available.
There is no new solver, model dispatch or research parameter.

## Causal action comparison

The remote comparison used one qualified eight-thread Linux/MKL environment,
five complex columns from seed 973, four timed repetitions in alternating order,
and a first-use call recorded separately. Times below are median seconds for a
complete action application; they are not complete-solve speedups.

The boson input is the repository's
[case207 Hamiltonian](../../harness/benchmarks/numerical/set-2/case-207/model.json)
and [physical conditions](../../harness/benchmarks/numerical/set-2/case-207/physical_conditions.json),
with shape `[2,4]`: 16 physical sites, 10,003,396 selected support rows.
The independent family uses `translations_test.periodic('spin_one', 15,
complex_hopping=True)`, local charges `[-2,0,2]`, total charge zero and
1,787,607 selected support rows.

| Input / momentum | Block dimension | Original | Directory only | Digits only | Both |
| --- | ---: | ---: | ---: | ---: | ---: |
| Boson / `(0,0)` | 1,250,970 | 4.6244 | 4.0364 | 4.0246 | 2.8498 |
| Boson / `(1,1)` | 1,250,246 | 4.7310 | 4.2286 | 4.1718 | 2.9235 |
| Spin one / `0` | 119,183 | 0.08589 | 0.07738 | 0.07461 | 0.05643 |
| Spin one / `1` | 119,170 | 0.08221 | 0.07192 | 0.07433 | 0.06023 |

All four implementations produced bitwise-identical outputs in these controls.
The combined adapter took about 5.4 ms to construct for each large boson block,
versus 1.4–1.5 ms originally. Its first use took 4.22–4.29 s, versus 4.78–5.10 s;
these include the actual cache/compilation state and are not cold-cache guarantees.
Shared Hamiltonian/translation preparation took 90.93 s and is unchanged.

## Complete standard-solver commands

Each variant ran in a fresh child process, including imports, Hamiltonian/support
preparation, the public `ed.solve`, independent residual application through the
original action, and output. Both used native SLEPc 3.25.1 / PETSc 3.25.4 LOBPCG,
six requested states, seed 437, absolute residual target `1e-8`, and maximum 800
iterations. No initial states or changed numerical tolerances were supplied.

| Input / momentum | Dimension | Original command | Changed command | Original solve | Changed solve |
| --- | ---: | ---: | ---: | ---: | ---: |
| Case207, shape `[2,3]` / `(1,1)` | 19,386 | 91.70 s | 63.02 s | 85.17 s | 56.62 s |
| Spin one, 15 sites / `1` | 119,170 | 38.89 s | 33.36 s | 23.69 s | 18.41 s |

Both variants returned all six states with exactly equal energies and residuals.
The maximum independently checked residuals were `9.845e-9` and `7.705e-9`.
Cross-span overlap singular values differed from one by at most `1.4e-15`.
Native iteration/action counts also matched: 693 / 14,094 for the boson input
and 71 / 1,590 for spin one. Process peak RSS was 0.337/0.343 GB and
0.639/0.683 GB respectively; these include compilation and the original action
retained for validation, not just the directory's storage.

The complete-solve comparisons are smaller than the million-row action control.
No complete-solve acceleration at that larger dimension or universal speedup
is claimed. The whole-command comparisons, rather than the larger warmed
action ratio alone, justify retaining this small shared implementation change.

## Correctness and qualification boundary

Seventy-five affected controls passed, with native real/complex solver controls
in separate processes as required by PETSc. Coverage includes explicit physical
matrices, mixed local dimensions, joint/modular charges, fermionic signs, real
operators with complex factors, momentum projection, strided inputs, thread
independence and the optional fallback. The added adverse control exercises
sparse support, empty directory intervals and actual transitions reaching
int64's maximum. The bounded common development gate also passed.

Original autonomous studies continue on their frozen source. This performance
change does not complete [#357](https://github.com/TanTsiChen/autoTQFT/issues/357)
or the nineteen-input scientific release qualification in
[#136](https://github.com/TanTsiChen/autoTQFT/issues/136).

Retained comparison bindings (SHA-256):

- Four-way action result: `8b8ef2c4b6b3973018b65dcdc14b16332592ca115a5777a2e492319c0f58fdcd`.
- Complete-solve result: `c2323262a81c0a59c9082f457f95fe6b5584ac29eeda9b1953b8cc0a62d96a9e`.
