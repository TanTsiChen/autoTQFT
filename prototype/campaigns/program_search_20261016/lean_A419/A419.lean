import Mathlib

/-!
# The rank–dimension law A419: its finite-group content

Conjecture A419 (AI-proposed, program search 2026-10-16). For every unitary fusion category
`C`, `FPdim(C) ≤ b^(rank C - 1)`, where `b = (5 + √5)/2 = FPdim(Fib)`.

For `C = Rep(G)` the rank is the number of conjugacy classes `k(G)` and `FPdim = |G|`, so A419
contains the purely group-theoretic statement

  `|G| ≤ b ^ (k(G) - 1)`   for every finite group `G`.

A lower bound on `k(G)` of this logarithmic kind is an OPEN problem (Brauer's Problem 3;
Bertram's question `k(G) > log₃ |G|`).

**Part I (expected provable):**
* the arithmetic of `b`;
* the Fibonacci equality;
* closure under products;
* the class-equation lemma for `p`-groups, `n (p - 1) + 1 ≤ k(P)` when `|P| = pⁿ`, and its
  consequence `|P| ≤ 2^(k(P) - 1)`;
* the nilpotent case.

**Part II (OPEN):** `a419_group`, the statement for all finite groups. Do not expect to settle
it. Partial results, such as further classes of groups, are welcome as NEW theorems.

If a statement below is mis-formalized, say so precisely in the summary and add a corrected
version as a new theorem. Do not edit the existing statements.
-/

open Real

namespace A419

/-- The Fibonacci base `b = (5 + √5)/2 = FPdim(Fib)`. -/
noncomputable def b : ℝ := (5 + Real.sqrt 5) / 2

/-- The number of conjugacy classes `k(G)`. -/
noncomputable def k (G : Type*) [Group G] : ℕ := Nat.card (ConjClasses G)

/-! ## Part I -/

theorem two_le_b : (2 : ℝ) ≤ b := by
  have h := Real.sqrt_nonneg 5
  unfold b
  linarith

theorem b_lt_four : b < 4 := by
  have h : Real.sqrt 5 < 3 := by
    rw [Real.sqrt_lt' (by norm_num)]
    norm_num
  unfold b
  linarith

/-- Fibonacci: `1 + φ² = b`, where `φ = (1 + √5)/2` is the dimension of the nontrivial simple. -/
theorem fib_equality : 1 + ((1 + Real.sqrt 5) / 2) ^ 2 = b := by
  have h : Real.sqrt 5 ^ 2 = 5 := Real.sq_sqrt (by norm_num)
  unfold b
  linear_combination h / 4

/-- Products: if `x ≤ b^(m-1)` and `y ≤ b^(n-1)` with `m, n ≥ 1`, then `x y ≤ b^(m n - 1)`. This is
what makes A419 closed under Deligne products, where ranks multiply. -/
theorem prod_closure (x y : ℝ) (m n : ℕ) (hm : 1 ≤ m) (hn : 1 ≤ n) (hx0 : 0 ≤ x)
    (hx : x ≤ b ^ (m - 1)) (hy : y ≤ b ^ (n - 1)) : x * y ≤ b ^ (m * n - 1) := by
  have hb1 : (1 : ℝ) ≤ b := le_trans (by norm_num) two_le_b
  have hb0 : (0 : ℝ) ≤ b := le_trans zero_le_one hb1
  have hexp : (m - 1) + (n - 1) ≤ m * n - 1 := by
    obtain ⟨m', rfl⟩ : ∃ m', m = m' + 1 := ⟨m - 1, by omega⟩
    obtain ⟨n', rfl⟩ : ∃ n', n = n' + 1 := ⟨n - 1, by omega⟩
    have : (m' + 1) * (n' + 1) = m' * n' + m' + n' + 1 := by ring
    rw [this]
    omega
  have key : b ^ (m - 1) * b ^ (n - 1) ≤ b ^ (m * n - 1) := by
    rw [← pow_add]
    exact pow_le_pow_right₀ hb1 hexp
  rcases le_or_gt 0 y with hy0 | hy0
  · calc x * y ≤ b ^ (m - 1) * b ^ (n - 1) :=
          mul_le_mul hx hy hy0 (pow_nonneg hb0 _)
      _ ≤ _ := key
  · calc x * y ≤ 0 := mul_nonpos_of_nonneg_of_nonpos hx0 hy0.le
      _ ≤ _ := pow_nonneg hb0 _

theorem isConj_prod_iff {G H : Type*} [Group G] [Group H] (x y : G × H) :
    IsConj x y ↔ IsConj x.1 y.1 ∧ IsConj x.2 y.2 := by
  constructor
  · rintro ⟨c, hc⟩
    refine ⟨⟨⟨c.val.1, c.inv.1, ?_, ?_⟩, ?_⟩,
      ⟨⟨c.val.2, c.inv.2, ?_, ?_⟩, ?_⟩⟩
    · exact congrArg Prod.fst c.val_inv
    · exact congrArg Prod.fst c.inv_val
    · exact congrArg Prod.fst hc.eq
    · exact congrArg Prod.snd c.val_inv
    · exact congrArg Prod.snd c.inv_val
    · exact congrArg Prod.snd hc.eq
  · rintro ⟨⟨c, hc⟩, ⟨d, hd⟩⟩
    refine ⟨⟨((c : G), (d : H)), ((c⁻¹ : Gˣ), (d⁻¹ : Hˣ)), ?_, ?_⟩, ?_⟩
    · exact Prod.ext (Units.mul_inv c) (Units.mul_inv d)
    · exact Prod.ext (Units.inv_mul c) (Units.inv_mul d)
    · exact Prod.ext hc.eq hd.eq

noncomputable def conjClassesProdEquiv (G H : Type*) [Group G] [Group H] :
    ConjClasses (G × H) ≃ ConjClasses G × ConjClasses H :=
  Equiv.ofBijective (fun c => (ConjClasses.map (MonoidHom.fst G H) c,
      ConjClasses.map (MonoidHom.snd G H) c)) (by
    constructor
    · intro a b hab
      obtain ⟨x, rfl⟩ := ConjClasses.mk_surjective a
      obtain ⟨y, rfl⟩ := ConjClasses.mk_surjective b
      rw [ConjClasses.mk_eq_mk_iff_isConj, isConj_prod_iff]
      exact ⟨ConjClasses.mk_eq_mk_iff_isConj.mp (congrArg Prod.fst hab),
        ConjClasses.mk_eq_mk_iff_isConj.mp (congrArg Prod.snd hab)⟩
    · rintro ⟨f, g⟩
      obtain ⟨x, rfl⟩ := ConjClasses.mk_surjective f
      obtain ⟨y, rfl⟩ := ConjClasses.mk_surjective g
      exact ⟨ConjClasses.mk (x, y), rfl⟩)

/-- Conjugacy classes of a direct product: `k(G × H) = k(G) k(H)`. -/
theorem k_prod (G H : Type*) [Group G] [Group H] [Finite G] [Finite H] :
    k (G × H) = k G * k H := by
  unfold k
  rw [Nat.card_congr (conjClassesProdEquiv G H), Nat.card_prod]

theorem isConj_pi_iff {ι : Type*} {G : ι → Type*} [∀ i, Group (G i)] (x y : ∀ i, G i) :
    IsConj x y ↔ ∀ i, IsConj (x i) (y i) := by
  constructor
  · rintro ⟨c, hc⟩ i
    refine ⟨⟨c.val i, c.inv i, ?_, ?_⟩, ?_⟩
    · exact congrFun c.val_inv i
    · exact congrFun c.inv_val i
    · exact congrFun hc.eq i
  · intro h
    choose c hc using h
    refine ⟨⟨fun i => (c i : G i), fun i => ((c i)⁻¹ : (G i)ˣ), ?_, ?_⟩, ?_⟩
    · funext i; exact Units.mul_inv (c i)
    · funext i; exact Units.inv_mul (c i)
    · funext i; exact (hc i).eq

noncomputable def conjClassesPiEquiv {ι : Type*} (G : ι → Type*) [∀ i, Group (G i)] :
    ConjClasses (∀ i, G i) ≃ ∀ i, ConjClasses (G i) :=
  Equiv.ofBijective (fun c i => ConjClasses.map (Pi.evalMonoidHom G i) c) (by
    constructor
    · intro a b hab
      obtain ⟨x, rfl⟩ := ConjClasses.mk_surjective a
      obtain ⟨y, rfl⟩ := ConjClasses.mk_surjective b
      rw [ConjClasses.mk_eq_mk_iff_isConj, isConj_pi_iff]
      intro i
      exact ConjClasses.mk_eq_mk_iff_isConj.mp (congrFun hab i)
    · intro f
      choose x hx using fun i => ConjClasses.mk_surjective (f i)
      exact ⟨ConjClasses.mk x, funext fun i => hx i⟩)


theorem k_pi {ι : Type*} [Fintype ι] (G : ι → Type*) [∀ i, Group (G i)] :
    k (∀ i, G i) = ∏ i, k (G i) := by
  unfold k
  rw [Nat.card_congr (conjClassesPiEquiv G), Nat.card_pi]

/-- Arithmetic core of the class-equation lemma: if a multiset of powers of `p` has sum
`≡ -1 (mod pⁿ)`, then it has at least `n (p - 1)` elements. -/
theorem card_ge_of_powers_sum_dvd (p : ℕ) (hp : 1 < p) :
    ∀ (n : ℕ) (M : Multiset ℕ), (∀ x ∈ M, ∃ e, x = p ^ e) → p ^ n ∣ M.sum + 1 →
      n * (p - 1) ≤ Multiset.card M := by
  intro n
  induction n with
  | zero => intro M _ _; simp
  | succ n ih =>
    intro M hM hdvd
    set A := M.filter (fun x => x = 1) with hA
    set B := M.filter (fun x => ¬ x = 1) with hB
    have hAB : A + B = M := Multiset.filter_add_not _ M
    have hArep : A = Multiset.replicate (Multiset.card A) 1 := by
      apply Multiset.eq_replicate_card.mpr
      intro x hx
      exact (Multiset.mem_filter.mp hx).2
    have hAsum : A.sum = Multiset.card A := by
      rw [hArep, Multiset.sum_replicate, Multiset.card_replicate, smul_eq_mul, mul_one]
    have hBdiv : ∀ x ∈ B, p ∣ x ∧ ∃ e, x / p = p ^ e := by
      intro x hx
      obtain ⟨hxM, hx1⟩ := Multiset.mem_filter.mp hx
      obtain ⟨e, rfl⟩ := hM x hxM
      cases e with
      | zero => exact absurd (pow_zero p) hx1
      | succ e =>
        refine ⟨dvd_pow_self p (Nat.succ_ne_zero e), e, ?_⟩
        rw [pow_succ, Nat.mul_div_cancel _ (by omega)]
    set B' := B.map (fun x => x / p) with hB'
    have hBsum : B.sum = p * B'.sum := by
      rw [hB', ← Multiset.sum_map_mul_left]
      conv_lhs => rw [← Multiset.map_id B]
      congr 1
      apply Multiset.map_congr rfl
      intro x hx
      exact (Nat.mul_div_cancel' (hBdiv x hx).1).symm
    set c := Multiset.card A with hc
    have hMsum : M.sum = c + p * B'.sum := by
      rw [← hAB, Multiset.sum_add, hAsum, hBsum]
    have hpc : p ∣ c + 1 := by
      have h1 : p ∣ M.sum + 1 := (dvd_pow_self p (Nat.succ_ne_zero n)).trans hdvd
      rw [hMsum] at h1
      have h2 : c + p * B'.sum + 1 = p * B'.sum + (c + 1) := by ring
      rw [h2] at h1
      exact (Nat.dvd_add_right (dvd_mul_right p _)).mp h1
    obtain ⟨r, hr⟩ := hpc
    have hr1 : 1 ≤ r := by
      rcases Nat.eq_zero_or_pos r with h | h
      · rw [h, mul_zero] at hr; omega
      · exact h
    obtain ⟨q, rfl⟩ : ∃ q, r = q + 1 := ⟨r - 1, by omega⟩
    set M' := B' + Multiset.replicate q 1 with hM'
    have hM'pow : ∀ x ∈ M', ∃ e, x = p ^ e := by
      intro x hx
      rcases Multiset.mem_add.mp hx with hx | hx
      · obtain ⟨y, hy, rfl⟩ := Multiset.mem_map.mp hx
        obtain ⟨e, he⟩ := (hBdiv y hy).2
        exact ⟨e, he⟩
      · exact ⟨0, by rw [Multiset.eq_of_mem_replicate hx, pow_zero]⟩
    have hM'sum : M'.sum = B'.sum + q := by
      rw [hM', Multiset.sum_add, Multiset.sum_replicate, smul_eq_mul, mul_one]
    have hkey : M.sum + 1 = p * (M'.sum + 1) := by
      rw [hMsum, hM'sum]
      have : c + p * B'.sum + 1 = (c + 1) + p * B'.sum := by ring
      rw [this, hr]
      ring
    have hdvd' : p ^ n ∣ M'.sum + 1 := by
      rw [hkey, pow_succ'] at hdvd
      exact Nat.dvd_of_mul_dvd_mul_left (by omega) hdvd
    have hih := ih M' hM'pow hdvd'
    have hcardM' : Multiset.card M' = Multiset.card B + q := by
      rw [hM', Multiset.card_add, Multiset.card_replicate, hB', Multiset.card_map]
    have hcardM : Multiset.card M = c + Multiset.card B := by
      rw [← hAB, Multiset.card_add]
    rw [hcardM]
    rw [hcardM'] at hih
    have hq : q ≤ p * q := Nat.le_mul_of_pos_left q (by omega)
    have hcq : c + 1 = p * q + p := by rw [hr]; ring
    have : (n + 1) * (p - 1) = n * (p - 1) + (p - 1) := by ring
    rw [this]
    omega

theorem class_one_ncard (P : Type*) [Group P] :
    (ConjClasses.mk (1 : P)).carrier.ncard = 1 := by
  have : (ConjClasses.mk (1 : P)).carrier = {1} := by
    ext g
    rw [ConjClasses.mem_carrier_iff_mk_eq, ConjClasses.mk_eq_mk_iff_isConj, Set.mem_singleton_iff]
    constructor
    · intro h; exact isConj_one_right.mp h.symm
    · rintro rfl; exact IsConj.refl _
  rw [this, Set.ncard_singleton]

theorem pgroup_class_ncard_pow (p n : ℕ) [hp : Fact p.Prime] (P : Type*) [Group P] [Finite P]
    (hP : Nat.card P = p ^ n) (c : ConjClasses P) : ∃ e, c.carrier.ncard = p ^ e := by
  obtain ⟨g, rfl⟩ := ConjClasses.mk_surjective c
  have hPG : IsPGroup p (ConjAct P) :=
    IsPGroup.of_equiv (IsPGroup.of_card hP) (ConjAct.toConjAct (G := P))
  obtain ⟨e, he⟩ := hPG.card_orbit g
  refine ⟨e, ?_⟩
  rw [← ConjAct.orbit_eq_carrier_conjClasses]
  exact (Nat.card_coe_set_eq _).symm.trans he

/-- **Class-equation lemma.** A group of order `pⁿ` has at least `n (p - 1) + 1` conjugacy
classes. -/
theorem pgroup_classes (p n : ℕ) [hp : Fact p.Prime] (P : Type*) [Group P] [Finite P]
    (hP : Nat.card P = p ^ n) : n * (p - 1) + 1 ≤ k P := by
  classical
  haveI : Fintype (ConjClasses P) := Fintype.ofFinite _
  have hsum := Group.sum_card_conj_classes_eq_card P
  rw [finsum_eq_sum_of_fintype, hP,
    ← Finset.add_sum_erase _ _ (Finset.mem_univ (ConjClasses.mk (1 : P))),
    class_one_ncard] at hsum
  set M := ((Finset.univ : Finset (ConjClasses P)).erase (ConjClasses.mk 1)).val.map
    (fun c => c.carrier.ncard) with hM
  have hMsum : M.sum + 1 = p ^ n := by
    rw [hM, ← Finset.sum_eq_multiset_sum, add_comm]
    exact hsum
  have hMpow : ∀ x ∈ M, ∃ e, x = p ^ e := by
    intro x hx
    obtain ⟨c, _, rfl⟩ := Multiset.mem_map.mp hx
    obtain ⟨e, he⟩ := pgroup_class_ncard_pow p n P hP c
    exact ⟨e, he⟩
  have h := card_ge_of_powers_sum_dvd p hp.out.one_lt n M hMpow (by rw [hMsum])
  have hcard : Multiset.card M = k P - 1 := by
    rw [hM, Multiset.card_map, Finset.card_val,
      Finset.card_erase_of_mem (Finset.mem_univ _), Finset.card_univ, k,
      Nat.card_eq_fintype_card]
  have hk : 1 ≤ k P := by
    unfold k
    exact Nat.card_pos
  omega

/-- `m < 2 ^ m`, proved directly (robust across library versions). -/
theorem lt_two_pow_aux (m : ℕ) : m < 2 ^ m := by
  induction m with
  | zero => norm_num
  | succ m ih => rw [pow_succ]; omega

/-- `p ≤ 2 ^ (p - 1)` for every natural number `p`. -/
theorem le_two_pow_pred (p : ℕ) : p ≤ 2 ^ (p - 1) := by
  rcases Nat.eq_zero_or_pos p with h | h
  · rw [h]; norm_num
  · have := lt_two_pow_aux (p - 1)
    omega

/-- `1 ≤ k(G)` for a finite group. -/
theorem one_le_k (G : Type*) [Group G] [Finite G] : 1 ≤ k G := by
  unfold k
  exact Nat.card_pos

/-- `2 ^ m ≤ b ^ m` in `ℝ`. -/
theorem two_pow_le_b_pow (m : ℕ) : (2 : ℝ) ^ m ≤ b ^ m :=
  pow_le_pow_left₀ (by norm_num) two_le_b m

/-- Consequence: `|P| ≤ 2^(k(P) - 1)` for a `p`-group `P`. -/
theorem pgroup_card_le (p n : ℕ) [hp : Fact p.Prime] (P : Type*) [Group P] [Finite P]
    (hP : Nat.card P = p ^ n) : Nat.card P ≤ 2 ^ (k P - 1) := by
  have hk := pgroup_classes p n P hP
  have hp1 : 1 ≤ p := hp.out.one_lt.le
  rw [hP]
  calc p ^ n ≤ (2 ^ (p - 1)) ^ n := Nat.pow_le_pow_left (le_two_pow_pred p) n
    _ = 2 ^ (n * (p - 1)) := by rw [← pow_mul, mul_comm]
    _ ≤ 2 ^ (k P - 1) := Nat.pow_le_pow_right (by norm_num) (by omega)

/-- A419 for `p`-groups. -/
theorem a419_pgroup (p n : ℕ) [hp : Fact p.Prime] (P : Type*) [Group P] [Finite P]
    (hP : Nat.card P = p ^ n) : (Nat.card P : ℝ) ≤ b ^ (k P - 1) := by
  have h := pgroup_card_le p n P hP
  calc (Nat.card P : ℝ) ≤ ((2 ^ (k P - 1) : ℕ) : ℝ) := by exact_mod_cast h
    _ = (2 : ℝ) ^ (k P - 1) := by push_cast; ring
    _ ≤ b ^ (k P - 1) := two_pow_le_b_pow _

/-- Isomorphic groups have the same number of conjugacy classes. -/
theorem k_congr {G H : Type*} [Group G] [Group H] (e : G ≃* H) : k G = k H := by
  unfold k
  refine Nat.card_congr
    { toFun := ConjClasses.map e.toMonoidHom
      invFun := ConjClasses.map e.symm.toMonoidHom
      left_inv := ?_
      right_inv := ?_ }
  · intro c
    obtain ⟨g, rfl⟩ := ConjClasses.mk_surjective c
    change ConjClasses.mk (e.symm (e g)) = ConjClasses.mk g
    rw [e.symm_apply_apply]
  · intro c
    obtain ⟨g, rfl⟩ := ConjClasses.mk_surjective c
    change ConjClasses.mk (e (e.symm g)) = ConjClasses.mk g
    rw [e.apply_symm_apply]

/-- Finite version of `prod_closure`. -/
theorem prod_closure_finset {ι : Type*} (s : Finset ι) (x : ι → ℝ) (m : ι → ℕ)
    (hm : ∀ i, 1 ≤ m i) (hx0 : ∀ i, 0 ≤ x i) (hx : ∀ i, x i ≤ b ^ (m i - 1)) :
    ∏ i ∈ s, x i ≤ b ^ (∏ i ∈ s, m i - 1) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | insert a s ha ih =>
    rw [Finset.prod_insert ha, Finset.prod_insert ha]
    have hpos : 0 < ∏ i ∈ s, m i := Finset.prod_pos (fun i _ => hm i)
    exact prod_closure (x a) (∏ i ∈ s, x i) (m a) (∏ i ∈ s, m i) (hm a) hpos (hx0 a) (hx a) ih

/-- The group form of A419 is closed under finite direct products. -/
theorem a419_pi {ι : Type*} [Finite ι] (G : ι → Type*) [∀ i, Group (G i)] [∀ i, Finite (G i)]
    (h : ∀ i, (Nat.card (G i) : ℝ) ≤ b ^ (k (G i) - 1)) :
    (Nat.card (∀ i, G i) : ℝ) ≤ b ^ (k (∀ i, G i) - 1) := by
  haveI : Fintype ι := Fintype.ofFinite ι
  rw [k_pi, Nat.card_pi, Nat.cast_prod]
  exact prod_closure_finset Finset.univ (fun i => (Nat.card (G i) : ℝ)) (fun i => k (G i))
    (fun i => one_le_k (G i)) (fun i => Nat.cast_nonneg _) h

/-- The group form of A419 is invariant under isomorphism. -/
theorem a419_of_mulEquiv {G H : Type*} [Group G] [Group H] (e : G ≃* H)
    (h : (Nat.card G : ℝ) ≤ b ^ (k G - 1)) : (Nat.card H : ℝ) ≤ b ^ (k H - 1) := by
  rw [← k_congr e, ← Nat.card_congr e.toEquiv]
  exact h

/-- A419 for finite nilpotent groups (the direct product of their Sylow subgroups). -/
theorem a419_nilpotent (G : Type*) [Group G] [Finite G] [Group.IsNilpotent G] :
    (Nat.card G : ℝ) ≤ b ^ (k G - 1) := by
  have hn : Group.IsNilpotent G := inferInstance
  obtain ⟨e⟩ := ((isNilpotent_of_finite_tfae (G := G)).out 1 5).mp hn
  refine a419_of_mulEquiv e (a419_pi _ fun p => a419_pi _ fun P => ?_)
  haveI : Fact (p : ℕ).Prime := ⟨Nat.prime_of_mem_primeFactors p.2⟩
  exact a419_pgroup p _ P (Sylow.card_eq_multiplicity P)

/-- A419 for abelian groups (the pointed case: `k(G) = |G|`). -/
theorem a419_comm (G : Type*) [CommGroup G] [Finite G] :
    (Nat.card G : ℝ) ≤ b ^ (k G - 1) := by
  have hk : k G = Nat.card G := by
    unfold k
    exact (Nat.card_congr (Equiv.ofBijective _ ConjClasses.mk_bijective)).symm
  have h1 : 1 ≤ Nat.card G := Nat.card_pos
  have h2 : Nat.card G ≤ 2 ^ (Nat.card G - 1) := by
    have := lt_two_pow_aux (Nat.card G - 1)
    omega
  rw [hk]
  calc (Nat.card G : ℝ) ≤ ((2 ^ (Nat.card G - 1) : ℕ) : ℝ) := by exact_mod_cast h2
    _ = (2 : ℝ) ^ (Nat.card G - 1) := by push_cast; ring
    _ ≤ b ^ (Nat.card G - 1) := two_pow_le_b_pow _

/-! ## Part II (OPEN): the group form of A419 -/

/-- **A419 for all finite groups (OPEN; Brauer/Bertram-type).** -/
theorem a419_group (G : Type*) [Group G] [Finite G] :
    (Nat.card G : ℝ) ≤ b ^ (k G - 1) := by
  sorry

/-! ## Part II: partial results (new theorems) -/

section PartII

/-- If every element of the subgroup `H` commutes with `x`, then the conjugacy class of `x` has
at most `[G : H]` elements. -/
theorem ncard_conjClass_le_index {G : Type*} [Group G] [Finite G] (x : G) (H : Subgroup G)
    (hH : ∀ h ∈ H, h * x = x * h) : (ConjClasses.mk x).carrier.ncard ≤ H.index := by
  have hconj : ∀ y : (ConjClasses.mk x).carrier, ∃ g : G, g * x * g⁻¹ = y.1 := by
    rintro ⟨y, hy⟩
    rw [ConjClasses.mem_carrier_iff_mk_eq, ConjClasses.mk_eq_mk_iff_isConj] at hy
    exact isConj_iff.mp hy.symm
  choose g hg using hconj
  have hinj : Function.Injective (fun y => ((g y : G) : G ⧸ H)) := by
    intro y z hyz
    have h1 : (g y)⁻¹ * g z ∈ H := QuotientGroup.eq.mp hyz
    have h2 := hH _ h1
    apply Subtype.ext
    rw [← hg y, ← hg z]
    have hc : g z = g y * ((g y)⁻¹ * g z) := by group
    rw [hc]
    calc g y * x * (g y)⁻¹
        = g y * (x * ((g y)⁻¹ * g z)) * ((g y)⁻¹ * g z)⁻¹ * (g y)⁻¹ := by group
      _ = g y * (((g y)⁻¹ * g z) * x) * ((g y)⁻¹ * g z)⁻¹ * (g y)⁻¹ := by rw [h2]
      _ = g y * ((g y)⁻¹ * g z) * x * (g y * ((g y)⁻¹ * g z))⁻¹ := by group
  rw [← Nat.card_coe_set_eq]
  exact Nat.card_le_card_of_injective _ hinj

/-- **Counting lemma for a normal subgroup.** Let `A ⊴ G` and suppose every conjugacy class of
`G` meeting `A` has at most `s` elements. Then there is `t` (the number of non-identity classes of
`G` inside `A`) with `|A| ≤ 1 + s t` and `t + k(G/A) ≤ k(G)`. -/
theorem classes_normal_count {G : Type*} [Group G] [Finite G] (A : Subgroup G) [A.Normal]
    (s : ℕ) (hs : ∀ x ∈ A, (ConjClasses.mk x).carrier.ncard ≤ s) :
    ∃ t : ℕ, Nat.card A ≤ 1 + s * t ∧ t + k (G ⧸ A) ≤ k G := by
  classical
  haveI : Fintype G := Fintype.ofFinite G
  haveI : Fintype (ConjClasses G) := Fintype.ofFinite _
  haveI : Fintype (ConjClasses (G ⧸ A)) := Fintype.ofFinite _
  set q : G →* G ⧸ A := QuotientGroup.mk' A with hq
  set F : Finset (ConjClasses G) :=
    Finset.univ.filter (fun c => ConjClasses.map q c = ConjClasses.mk 1) with hF
  have hmemF : ∀ x : G, ConjClasses.mk x ∈ F ↔ x ∈ A := by
    intro x
    rw [hF, Finset.mem_filter]
    change (_ ∧ ConjClasses.mk (q x) = ConjClasses.mk 1) ↔ _
    rw [ConjClasses.mk_eq_mk_iff_isConj, isConj_one_left]
    exact ⟨fun h => (QuotientGroup.eq_one_iff x).mp h.2,
      fun h => ⟨Finset.mem_univ _, (QuotientGroup.eq_one_iff x).mpr h⟩⟩
  have h1F : ConjClasses.mk (1 : G) ∈ F := (hmemF 1).mpr A.one_mem
  -- the classes outside `A` surject onto the non-identity classes of `G ⧸ A`
  have hout : (Finset.univ.erase (ConjClasses.mk (1 : G ⧸ A))).card ≤
      (Finset.univ.filter (fun c => ¬ (ConjClasses.map q c = ConjClasses.mk 1))).card := by
    apply Finset.card_le_card_of_surjOn (ConjClasses.map q)
    intro d hd
    have hd1 : d ≠ ConjClasses.mk 1 := (Finset.mem_erase.mp hd).1
    obtain ⟨q, rfl⟩ := ConjClasses.mk_surjective d
    obtain ⟨g, rfl⟩ := QuotientGroup.mk'_surjective A q
    refine ⟨ConjClasses.mk g, ?_, rfl⟩
    rw [Finset.coe_filter]
    exact ⟨Finset.mem_univ _, hd1⟩
  have hsplit := Finset.card_filter_add_card_filter_not
    (s := (Finset.univ : Finset (ConjClasses G)))
    (fun c => ConjClasses.map q c = ConjClasses.mk 1)
  have hkG : k G = (Finset.univ : Finset (ConjClasses G)).card := by
    rw [k, Nat.card_eq_fintype_card, Finset.card_univ]
  have hkQ : k (G ⧸ A) = (Finset.univ.erase (ConjClasses.mk (1 : G ⧸ A))).card + 1 := by
    rw [k, Nat.card_eq_fintype_card, Finset.card_erase_of_mem (Finset.mem_univ _),
      Finset.card_univ]
    have : 0 < Fintype.card (ConjClasses (G ⧸ A)) := Fintype.card_pos
    omega
  -- the elements of `A` are partitioned by the classes in `F`
  have hA : Nat.card A = ∑ c ∈ F, c.carrier.ncard := by
    have h0 : Nat.card A = (Finset.univ.filter (fun x : G => x ∈ A)).card := by
      rw [Nat.card_eq_fintype_card, Fintype.card_subtype]
    rw [h0, Finset.card_eq_sum_card_fiberwise (f := ConjClasses.mk) (t := F)]
    · apply Finset.sum_congr rfl
      intro c hc
      obtain ⟨y, rfl⟩ := ConjClasses.mk_surjective c
      rw [Set.ncard_eq_toFinset_card']
      congr 1
      ext z
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, Set.mem_toFinset,
        ConjClasses.mem_carrier_iff_mk_eq]
      constructor
      · intro h; exact h.2
      · intro hz
        have : ConjClasses.mk z ∈ F := by rw [hz]; exact hc
        exact ⟨(hmemF z).mp this, hz⟩
    · intro x hx
      exact (hmemF x).mpr (Finset.mem_filter.mp hx).2
  refine ⟨F.card - 1, ?_, ?_⟩
  · rw [hA, ← Finset.add_sum_erase _ _ h1F, class_one_ncard]
    have hle : ∑ c ∈ F.erase (ConjClasses.mk 1), c.carrier.ncard ≤
        (F.erase (ConjClasses.mk 1)).card * s := by
      apply Finset.sum_le_card_nsmul
      intro c hc
      obtain ⟨y, rfl⟩ := ConjClasses.mk_surjective c
      exact hs y ((hmemF y).mp (Finset.mem_erase.mp hc).2)
    rw [Finset.card_erase_of_mem h1F] at hle
    rw [mul_comm s]
    omega
  · have hFpos : 1 ≤ F.card := Finset.card_pos.mpr ⟨_, h1F⟩
    rw [hkG, ← hsplit, hkQ]
    rw [← hF] at *
    omega

/-- `n ≤ b^(n-1)` for every natural number `n`. -/
theorem nat_le_b_pow_pred (n : ℕ) : (n : ℝ) ≤ b ^ (n - 1) := by
  have h2 : n ≤ 2 ^ (n - 1) := by
    rcases Nat.eq_zero_or_pos n with h | h
    · rw [h]; norm_num
    · have := lt_two_pow_aux (n - 1)
      omega
  calc (n : ℝ) ≤ ((2 ^ (n - 1) : ℕ) : ℝ) := by exact_mod_cast h2
    _ = (2 : ℝ) ^ (n - 1) := by push_cast; ring
    _ ≤ b ^ (n - 1) := two_pow_le_b_pow _

/-- `|G| = |A| · |G/A|`. -/
theorem card_eq_card_mul_card_quotient {G : Type*} [Group G] (A : Subgroup G) :
    Nat.card G = Nat.card A * Nat.card (G ⧸ A) := by
  rw [Subgroup.card_eq_card_quotient_mul_card_subgroup A, mul_comm]

/-- **Central extensions.** If `A` is a central subgroup of `G` and `G ⧸ A` satisfies the group
form of A419, then so does `G`. (Here `k(G) ≥ |A| + k(G/A) - 1`.) -/
theorem a419_of_central {G : Type*} [Group G] [Finite G] (A : Subgroup G) [A.Normal]
    (hA : A ≤ Subgroup.center G)
    (hQ : (Nat.card (G ⧸ A) : ℝ) ≤ b ^ (k (G ⧸ A) - 1)) :
    (Nat.card G : ℝ) ≤ b ^ (k G - 1) := by
  have hs : ∀ x ∈ A, (ConjClasses.mk x).carrier.ncard ≤ 1 := by
    intro x hx
    have h := ncard_conjClass_le_index x ⊤ (fun h _ =>
      (Subgroup.mem_center_iff.mp (hA hx) h))
    rwa [Subgroup.index_top] at h
  obtain ⟨t, hAt, htk⟩ := classes_normal_count A 1 hs
  have hkQ := one_le_k (G ⧸ A)
  have hb1 : (1 : ℝ) ≤ b := le_trans (by norm_num) two_le_b
  rw [card_eq_card_mul_card_quotient A, Nat.cast_mul]
  calc (Nat.card A : ℝ) * Nat.card (G ⧸ A) ≤ b ^ t * b ^ (k (G ⧸ A) - 1) := by
        apply mul_le_mul _ hQ (Nat.cast_nonneg _) (pow_nonneg (by linarith) _)
        exact (nat_le_b_pow_pred _).trans (pow_le_pow_right₀ hb1 (by omega))
    _ = b ^ (t + (k (G ⧸ A) - 1)) := by rw [pow_add]
    _ ≤ b ^ (k G - 1) := pow_le_pow_right₀ hb1 (by omega)

/-- `m² + m ≤ 3^m`. -/
theorem sq_add_le_three_pow (m : ℕ) : m ^ 2 + m ≤ 3 ^ m := by
  induction m with
  | zero => norm_num
  | succ m ih =>
    rcases Nat.lt_or_ge m 2 with h | h
    · interval_cases m <;> norm_num
    · have h3 : 3 ^ (m + 1) = 3 * 3 ^ m := by ring
      rw [h3]
      nlinarith

/-- Arithmetic step for `a419_of_abelian_normal`. -/
theorem abelian_normal_arith (m a t kQ : ℕ) (hkQ : 1 ≤ kQ) (ha : a ≤ 1 + m * t)
    (hm : m ^ 2 + m ≤ 3 ^ kQ) : m * a ≤ 3 ^ (t + kQ - 1) := by
  have h3 : 3 ^ kQ = 3 * 3 ^ (kQ - 1) := by
    rw [← pow_succ']; congr 1; omega
  have hma : m * a ≤ m + m ^ 2 * t := by
    calc m * a ≤ m * (1 + m * t) := Nat.mul_le_mul_left m ha
      _ = m + m ^ 2 * t := by ring
  rcases Nat.eq_zero_or_pos t with ht | ht
  · subst ht
    have hm1 : m ≤ 3 ^ (kQ - 1) := by
      rcases Nat.lt_or_ge m 2 with h | h
      · have := Nat.one_le_pow (kQ - 1) 3 (by norm_num)
        omega
      · nlinarith
    simp only [Nat.mul_zero, Nat.add_zero, Nat.zero_add] at hma ⊢
    omega
  · have htle : t ≤ 3 ^ (t - 1) := by
      have h1 := lt_two_pow_aux (t - 1)
      have h2 : 2 ^ (t - 1) ≤ 3 ^ (t - 1) := Nat.pow_le_pow_left (by norm_num) _
      omega
    have hexp : 3 ^ (t + kQ - 1) = 3 ^ (t - 1) * 3 ^ kQ := by
      rw [← pow_add]; congr 1; omega
    rw [hexp]
    calc m * a ≤ m + m ^ 2 * t := hma
      _ ≤ t * (m ^ 2 + m) := by nlinarith
      _ ≤ 3 ^ (t - 1) * 3 ^ kQ := Nat.mul_le_mul htle hm

/-- **Groups with an abelian normal subgroup.** Let `A` be an abelian normal subgroup of `G`
with quotient `Q = G ⧸ A` of order `m`. If `m² + m ≤ 3^k(Q)`, then `G` satisfies the group form
of A419. (Classes of `G` inside `A` have size `≤ m`, so `k(G) ≥ ⌈(|A|-1)/m⌉ + k(Q)`.) -/
theorem a419_of_abelian_normal {G : Type*} [Group G] [Finite G] (A : Subgroup G) [A.Normal]
    (hA : ∀ x ∈ A, ∀ y ∈ A, x * y = y * x)
    (hQ : Nat.card (G ⧸ A) ^ 2 + Nat.card (G ⧸ A) ≤ 3 ^ k (G ⧸ A)) :
    (Nat.card G : ℝ) ≤ b ^ (k G - 1) := by
  have hs : ∀ x ∈ A, (ConjClasses.mk x).carrier.ncard ≤ Nat.card (G ⧸ A) := by
    intro x hx
    exact ncard_conjClass_le_index x A (fun h hh => hA h hh x hx)
  obtain ⟨t, hAt, htk⟩ := classes_normal_count A _ hs
  have hkQ := one_le_k (G ⧸ A)
  have hnat := abelian_normal_arith _ _ t _ hkQ hAt hQ
  have hb3 : (3 : ℝ) ≤ b := by
    have h := Real.sqrt_nonneg 5
    have h1 : (1 : ℝ) ≤ Real.sqrt 5 := by
      rw [Real.le_sqrt (by norm_num) (by norm_num)]; norm_num
    unfold b; linarith
  have hb1 : (1 : ℝ) ≤ b := by linarith
  rw [card_eq_card_mul_card_quotient A, mul_comm]
  calc ((Nat.card (G ⧸ A) * Nat.card A : ℕ) : ℝ) ≤ ((3 ^ (t + k (G ⧸ A) - 1) : ℕ) : ℝ) := by
        exact_mod_cast hnat
    _ = (3 : ℝ) ^ (t + k (G ⧸ A) - 1) := by push_cast; ring
    _ ≤ b ^ (t + k (G ⧸ A) - 1) := pow_le_pow_left₀ (by norm_num) hb3 _
    _ ≤ b ^ (k G - 1) := pow_le_pow_right₀ hb1 (by omega)

/-- In a commutative group every conjugacy class is a singleton: `k(G) = |G|`. -/
theorem k_eq_card_of_comm (G : Type*) [CommGroup G] : k G = Nat.card G := by
  unfold k
  exact (Nat.card_congr (Equiv.ofBijective _ ConjClasses.mk_bijective)).symm

/-- **Metabelian groups.** A finite group whose commutator subgroup is abelian satisfies the
group form of A419. -/
theorem a419_metabelian (G : Type*) [Group G] [Finite G]
    (h : ∀ x ∈ commutator G, ∀ y ∈ commutator G, x * y = y * x) :
    (Nat.card G : ℝ) ≤ b ^ (k G - 1) := by
  have hk : k (G ⧸ commutator G) = Nat.card (G ⧸ commutator G) :=
    k_eq_card_of_comm (Abelianization G)
  apply a419_of_abelian_normal (commutator G) h
  rw [hk]
  exact sq_add_le_three_pow _

/-- **Central extensions of metabelian groups.** If `G ⧸ Z(G)` is metabelian, then `G`
satisfies the group form of A419. -/
theorem a419_of_center_quotient_metabelian (G : Type*) [Group G] [Finite G]
    (h : ∀ x ∈ commutator (G ⧸ Subgroup.center G), ∀ y ∈ commutator (G ⧸ Subgroup.center G),
      x * y = y * x) :
    (Nat.card G : ℝ) ≤ b ^ (k G - 1) :=
  a419_of_central (Subgroup.center G) le_rfl (a419_metabelian _ h)

end PartII

end A419

#print axioms A419.a419_nilpotent
#print axioms A419.a419_metabelian
#print axioms A419.a419_of_center_quotient_metabelian
#print axioms A419.pgroup_classes
#print axioms A419.a419_group
