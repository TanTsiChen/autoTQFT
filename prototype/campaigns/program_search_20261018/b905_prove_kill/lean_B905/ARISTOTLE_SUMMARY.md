# Summary of changes for run 9101aeef-353d-4cb3-9e92-d3a9512ac503
I filled all six `sorry`s in `B905.lean`. Part II turned out to be true: `triplyEven_liu` is proved for every length `n`, so there is no counterexample code.

`#print axioms` reports only `propext`, `Classical.choice` and `Quot.sound` for all six theorems. Nothing in the file uses `sorry`, `admit`, `axiom`, `opaque`, `implemented_by` or `native_decide`. The only edits are the six proof bodies plus new helper lemmas; no existing statement or definition changed.

**Lean version.** `lean-toolchain` asks for Lean v4.35.0-rc3, which isn't installed here and couldn't be downloaded. The pinned Mathlib (commit `8f9d9cf`) is built for Lean v4.28.0, so I checked everything with that: `lake +leanprover/lean4:v4.28.0 build B905` succeeds with no errors or warnings. I left `lean-toolchain` unchanged. For that reason I'm not listing a build target here, since the automatic check would run under the missing v4.35 toolchain and fail.

**Part I**
- **`c8_count`:** uses Mathlib's average-of-character lemma. The character sum is \(256 - 8|G|\), and it equals \(|G|\) times the dimension of the invariants, which is nonnegative, so \(|G| \le 32\).
- **`cubic_detect`:** evaluate the identity at the indicator vectors of \(\{i\}\), \(\{i,j\}\) and \(\{i,j,k\}\).
- **`triplyEven_16_sharp`:** the code is RM(1,4), spanned by the all-ones word and the four coordinate functions. All 32 codeword weights are checked by plain `decide`, and the dimension is 5 by linear independence.
- **`triplyEven_16` and `triplyEven_32`:** both follow from the general bound (\(16k \le 80\) and \(16k \le 160\)).

**Part II.** The general bound comes from a stronger statement, `master_bound`: if \(P\) is a code with all weights divisible by 4, supported on the support of a word \(y\), and \(I \le P\) satisfies \(4 \mid \mathrm{wt}(g \wedge p)\) for all \(g \in I\), \(p \in P\), then \(8(\dim P + \dim I) \le 5|y|\). The proof is by strong induction on \(|y|\). If \(I\) contains a word \(g \ne 0, y\), splitting the coordinates into the support of \(g\) and the rest gives two smaller instances whose dimensions add up exactly. Otherwise \(I \subseteq \{0,y\}\), and the bound follows from \(\dim P \le |y|/2\). Taking \(y\) = all-ones and \(P = I = C\) gives \(16\dim C \le 5n\). Direct sums of copies of RM(1,4) meet the bound with equality.

None of the statements is mis-formalized, so I added no corrected theorems. `c8_count` holds as stated for any finite group, not only elementary abelian 2-groups.

Most proofs use `rw`, `omega`, `ring`, `decide` and `simp only` with explicit lemma lists. A few general tactics remain that could behave differently on a newer Mathlib: `push_cast`, `positivity`, `linarith` and `exact_mod_cast` in `c8_count`, and `norm_num` in a few side goals.

Files:
- `B905.lean`
- `B905_STATUS.md`: what is proved and the Part II argument; nothing remains open.