/-
autoTQFT -- generic soundness kernel for partial-canonical pruning.

This theorem is independent of categorical rank and of the fusion-ring
equations.  A partial binary table may be pruned only when one relabelling has
an already-determined lexicographically smaller prefix.  Unknown coordinates
do not establish such a prefix.  Consequently every completion of the partial
table remains noncanonical under that relabelling.

The Julia implementation maps its values as follows:

  * `Int8(-1)` is `none` (unknown);
  * `Int8(0)` is `some false`;
  * `Int8(1)` is `some true`;
  * `plan.lexical_indices` is `left`;
  * one `plan.relabelled_indices` row is `right`.

Its `left < 0 || right < 0` branch therefore fails open, `left < right`
retains the state, and only `left > right` supplies `FirstGreaterAt` below.
-/

namespace AutoTQFT

/-- A full binary table respects every coordinate fixed by a partial table. -/
def Extends {n : Nat}
    (fixed : Fin n → Option Bool) (full : Fin n → Bool) : Prop :=
  ∀ i value, fixed i = some value → full i = value

/-- `left` and `right` agree before `k`, then `left` is one and `right` zero. -/
def FirstGreaterAt {n m : Nat}
    (fixed : Fin n → Option Bool)
    (left right : Fin m → Fin n) (k : Fin m) : Prop :=
  (∀ j, j < k →
    ∃ value, fixed (left j) = some value ∧
      fixed (right j) = some value) ∧
  fixed (left k) = some true ∧
  fixed (right k) = some false

/-- A concrete first-difference witness for strict lexicographic order. -/
def LexLessAt {m : Nat}
    (smaller larger : Fin m → Bool) (k : Fin m) : Prop :=
  (∀ j, j < k → smaller j = larger j) ∧
  smaller k = false ∧ larger k = true

/-- A strict lexicographic comparison witnessed at one finite coordinate. -/
def LexLess {m : Nat} (smaller larger : Fin m → Bool) : Prop :=
  ∃ k, LexLessAt smaller larger k

/--
If the partial table is already larger than one relabelled prefix, every full
completion still has that relabelled table strictly lexicographically smaller.
-/
theorem firstGreaterAt_excludes_every_completion
    {n m : Nat}
    (fixed : Fin n → Option Bool)
    (full : Fin n → Bool)
    (left right : Fin m → Fin n)
    (k : Fin m)
    (hExtends : Extends fixed full)
    (greater : FirstGreaterAt fixed left right k) :
    LexLess (fun j => full (right j)) (fun j => full (left j)) := by
  refine ⟨k, ?_, ?_, ?_⟩
  · intro j before
    obtain ⟨value, leftFixed, rightFixed⟩ := greater.1 j before
    change full (right j) = full (left j)
    rw [hExtends (left j) value leftFixed,
        hExtends (right j) value rightFixed]
  · exact hExtends (right k) false greater.2.2
  · exact hExtends (left k) true greater.2.1

/-- A completion with a smaller relabelled presentation is not canonical. -/
def CanonicalAgainst {n m : Nat}
    (full : Fin n → Bool) (left right : Fin m → Fin n) : Prop :=
  ¬ LexLess (fun j => full (right j)) (fun j => full (left j))

theorem firstGreaterAt_not_canonical
    {n m : Nat}
    (fixed : Fin n → Option Bool)
    (full : Fin n → Bool)
    (left right : Fin m → Fin n)
    (k : Fin m)
    (hExtends : Extends fixed full)
    (greater : FirstGreaterAt fixed left right k) :
    ¬ CanonicalAgainst full left right := by
  intro canonical
  exact canonical
    (firstGreaterAt_excludes_every_completion
      fixed full left right k hExtends greater)

end AutoTQFT
