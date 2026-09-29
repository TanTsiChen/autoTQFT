Created [SquareMoment.lean]($AUTOTQFT_WORK/multiplicity-budget/codex/pkg16/SquareMoment.lean). It compiles without warnings using the specified command in `instrMCPdev`. `TODO.md` is updated.

Using your moment notation, set `m := u * j` and `S := (Finset.univ.erase z₁).erase zV`. Under the explicit hypotheses in the file, the statements are:

| Theorem in `AutoTQFT` | Statement |
|---|---|
| `squareMoment_B` | `B m = (N : K) * k * t m` |
| `squareMoment_A` | `A m = 2 * (N : K) * t m` |
| `squareMoment_P` | `∑ z, w z * θ z ^ m = (d - d') * (ν m - (k : K) * t m / 2)` |
| `squareMoment_W` | `∑ z, w z = 2 * (N : K) + (N : K) ^ 2 * k ^ 2 / 2` |
| `squareMoment_P_rest` | `∑ z ∈ S, w z * θ z ^ m = (d - d') * (ν m - (k : K) * t m / 2) - (k : K) ^ 2 / 2` |
| `squareMoment_W_rest` | `∑ z ∈ S, w z = 2 * (N : K) + ((N : K) ^ 2 - 1) * k ^ 2 / 2` |

Each theorem printed exactly:
```text
[propext, Classical.choice, Quot.sound]
```

No conclusion deviations. `κ` and `D` are expanded in the source; redundant hypotheses are omitted, including `σ d' = d` and the twist values for `W_rest`. Both erasure theorems explicitly use `[DecidableEq Z]`. No prohibited proof placeholders or tactics remain.