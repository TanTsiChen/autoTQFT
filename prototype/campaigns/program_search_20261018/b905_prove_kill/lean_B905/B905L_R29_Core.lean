import Mathlib


/-!
# Round 29, abstract core: subadditivity of the affine-radical bound

Let `V` be a finite-dimensional vector space over `𝔽₂` and `τ : V → 𝔽₂` a function.
A pair `(B, P)` of subspaces is an *affine radical* of `τ` if `P ≤ B` and
`τ (x + p) = τ x + τ p` for all `x ∈ B`, `p ∈ P`.
For a subspace `K` (along which `τ` is invariant) and a constant `c`, `AffBound τ K c` says
`dim B + dim P ≤ c + 2 dim (B ⊓ K)` for every affine radical `(B, P)`.

Main result (`affBound_add`): if `τ₁` is `K₁`-invariant, `τ₂` is `K₂`-invariant, both vanish at
`0`, and `AffBound τ₁ K₁ c₁`, `AffBound τ₂ K₂ c₂`, then `AffBound (τ₁ + τ₂) (K₁ ⊓ K₂) (c₁ + c₂)`.
Iterated over finitely many blocks (`affBound_sum`), this turns a per-block bound into a bound
for a sum of block contributions.
-/

namespace B905.LatticeL
namespace R29

open Module

variable {V : Type*} [AddCommGroup V] [Module (ZMod 2) V]

/-- `(B, P)` is an affine radical of `τ`. -/
def IsAffRad (τ : V → ZMod 2) (B P : Submodule (ZMod 2) V) : Prop :=
  P ≤ B ∧ ∀ x ∈ B, ∀ p ∈ P, τ (x + p) = τ x + τ p

/-- `τ` is invariant under translation by `K`. -/
def IsInv (τ : V → ZMod 2) (K : Submodule (ZMod 2) V) : Prop :=
  ∀ x, ∀ k ∈ K, τ (x + k) = τ x

/-- The affine-radical bound. -/
def AffBound (τ : V → ZMod 2) (K : Submodule (ZMod 2) V) (c : ℕ) : Prop :=
  ∀ B P : Submodule (ZMod 2) V, IsAffRad τ B P →
    finrank (ZMod 2) B + finrank (ZMod 2) P ≤ c + 2 * finrank (ZMod 2) (B ⊓ K : Submodule _ V)

lemma isInv_inf_left {τ : V → ZMod 2} {K : Submodule (ZMod 2) V} (h : IsInv τ K)
    (K' : Submodule (ZMod 2) V) : IsInv τ (K ⊓ K') := fun x k hk => h x k hk.1

lemma isInv_add {τ₁ τ₂ : V → ZMod 2} {K₁ K₂ : Submodule (ZMod 2) V} (h₁ : IsInv τ₁ K₁)
    (h₂ : IsInv τ₂ K₂) : IsInv (τ₁ + τ₂) (K₁ ⊓ K₂) := by
  intro x k hk
  simp only [Pi.add_apply, h₁ x k hk.1, h₂ x k hk.2]

lemma char_two_add_self (a : ZMod 2) : a + a = 0 := by
  fin_cases a <;> decide

variable [FiniteDimensional (ZMod 2) V]

/-- The dimension formula, in the form used below. -/
lemma fr_sup (U W : Submodule (ZMod 2) V) :
    finrank (ZMod 2) (U ⊔ W : Submodule _ V) + finrank (ZMod 2) (U ⊓ W : Submodule _ V) =
      finrank (ZMod 2) U + finrank (ZMod 2) W :=
  Submodule.finrank_sup_add_finrank_inf_eq U W

lemma fr_mono {U W : Submodule (ZMod 2) V} (h : U ≤ W) :
    finrank (ZMod 2) U ≤ finrank (ZMod 2) W := Submodule.finrank_mono h

omit [FiniteDimensional (ZMod 2) V] in
/-- Enlarging the radical by `B ⊓ K₁ ⊓ K₂`. -/
lemma isAffRad_sup_M {τ₁ τ₂ : V → ZMod 2} {K₁ K₂ B P : Submodule (ZMod 2) V}
    (h₁ : IsInv τ₁ K₁) (h₂ : IsInv τ₂ K₂) (hr : IsAffRad (τ₁ + τ₂) B P) :
    IsAffRad (τ₁ + τ₂) B (P ⊔ (B ⊓ K₁ ⊓ K₂)) := by
  refine ⟨sup_le hr.1 (inf_le_left.trans inf_le_left), ?_⟩
  intro x hx q hq
  obtain ⟨p, hp, m, hm, rfl⟩ := Submodule.mem_sup.1 hq
  have hm1 : m ∈ K₁ := hm.1.2
  have hm2 : m ∈ K₂ := hm.2
  have hinv : IsInv (τ₁ + τ₂) (K₁ ⊓ K₂) := isInv_add h₁ h₂
  have e1 : (τ₁ + τ₂) (x + (p + m)) = (τ₁ + τ₂) (x + p) := by
    rw [← add_assoc]; exact hinv _ m ⟨hm1, hm2⟩
  have e2 : (τ₁ + τ₂) (p + m) = (τ₁ + τ₂) p := hinv _ m ⟨hm1, hm2⟩
  rw [e1, e2]; exact hr.2 x hx p hp

omit [FiniteDimensional (ZMod 2) V] in
/-- Option A for the first block: `(N ⊔ P, (B ⊓ K₁) ⊔ (P ⊓ N))` is an affine radical of `τ₁`,
where `N = (B ⊓ K₁) ⊔ (B ⊓ K₂)`. -/
lemma isAffRad_optA {τ₁ τ₂ : V → ZMod 2} {K₁ K₂ B P : Submodule (ZMod 2) V}
    (h₁ : IsInv τ₁ K₁) (h₂ : IsInv τ₂ K₂) (z₂ : τ₂ 0 = 0)
    (hr : IsAffRad (τ₁ + τ₂) B P) :
    IsAffRad τ₁ (((B ⊓ K₁) ⊔ (B ⊓ K₂)) ⊔ P) ((B ⊓ K₁) ⊔ (P ⊓ ((B ⊓ K₁) ⊔ (B ⊓ K₂)))) := by
  set N := (B ⊓ K₁) ⊔ (B ⊓ K₂) with hN
  have hNB : N ≤ B := sup_le inf_le_left inf_le_left
  have hNPB : N ⊔ P ≤ B := sup_le hNB hr.1
  refine ⟨sup_le (le_sup_left.trans le_sup_left) (inf_le_right.trans le_sup_left), ?_⟩
  -- key claim: for `p = k + k' ∈ P` with `k ∈ B ⊓ K₁`, `k' ∈ B ⊓ K₂`, and `z ∈ N ⊔ P`,
  -- `τ₁ (z + k') = τ₁ z + τ₁ k'`.
  have key : ∀ k ∈ B ⊓ K₁, ∀ k' ∈ B ⊓ K₂, k + k' ∈ P → ∀ z ∈ N ⊔ P,
      τ₁ (z + k') = τ₁ z + τ₁ k' := by
    intro k hk k' hk' hp
    -- `d₁ z = d₂ z` for `z ∈ B`
    set d₁ : V → ZMod 2 := fun z => τ₁ (z + k') + τ₁ z + τ₁ k'
    set d₂ : V → ZMod 2 := fun z => τ₂ (z + k) + τ₂ z + τ₂ k
    have hd : ∀ z ∈ B, d₁ z = d₂ z := by
      intro z hz
      have e := hr.2 z hz (k + k') hp
      simp only [Pi.add_apply] at e
      have a1 : τ₁ (z + (k + k')) = τ₁ (z + k') := by
        rw [show z + (k + k') = (z + k') + k by abel]; exact h₁ _ k hk.2
      have a2 : τ₂ (z + (k + k')) = τ₂ (z + k) := by
        rw [← add_assoc]; exact h₂ _ k' hk'.2
      have a3 : τ₁ (k + k') = τ₁ k' := by
        rw [add_comm]; exact h₁ _ k hk.2
      have a4 : τ₂ (k + k') = τ₂ k := h₂ _ k' hk'.2
      rw [a1, a2, a3, a4] at e
      simp only [d₁, d₂]
      linear_combination (norm := (ring_nf; reduce_mod_char)) e
    have hd1 : ∀ z, ∀ j ∈ K₁, d₁ (z + j) = d₁ z := by
      intro z j hj
      simp only [d₁]
      rw [show z + j + k' = (z + k') + j by abel, h₁ _ j hj, h₁ _ j hj]
    have hd2 : ∀ z, ∀ j ∈ K₂, d₂ (z + j) = d₂ z := by
      intro z j hj
      simp only [d₂]
      rw [show z + j + k = (z + k) + j by abel, h₂ _ j hj, h₂ _ j hj]
    -- `d₁` vanishes on `P`
    have hP : ∀ q ∈ P, d₁ q = 0 := by
      intro q hq
      have e := hr.2 k' hk'.1 q hq
      simp only [Pi.add_apply] at e
      have b1 : τ₂ (k' + q) = τ₂ q := by rw [add_comm]; exact h₂ _ k' hk'.2
      have b2 : τ₂ k' = 0 := by
        have := h₂ 0 k' hk'.2; rw [zero_add] at this; rw [this, z₂]
      rw [b1, b2] at e
      simp only [d₁]
      rw [add_comm q k']
      linear_combination (norm := (ring_nf; reduce_mod_char)) e
    -- `d₁` is `N`-invariant on `B`
    intro z hz
    obtain ⟨n, hn, q, hq, rfl⟩ := Submodule.mem_sup.1 hz
    obtain ⟨j₁, hj₁, j₂, hj₂, rfl⟩ := Submodule.mem_sup.1 hn
    have hqB : q ∈ B := hr.1 hq
    have : d₁ (j₁ + j₂ + q) = d₁ q := by
      rw [show j₁ + j₂ + q = (q + j₂) + j₁ by abel, hd1 _ j₁ hj₁.2,
        hd _ (B.add_mem hqB hj₂.1), hd2 _ j₂ hj₂.2, ← hd _ hqB]
    have h0 : d₁ (j₁ + j₂ + q) = 0 := by rw [this, hP q hq]
    simp only [d₁] at h0
    linear_combination (norm := (ring_nf; reduce_mod_char)) h0
  intro z hz q hq
  obtain ⟨k₀, hk₀, p, hp, rfl⟩ := Submodule.mem_sup.1 hq
  obtain ⟨k, hk, k', hk', hkk⟩ := Submodule.mem_sup.1 hp.2
  have hpP : p ∈ P := hp.1
  rw [← hkk] at hpP ⊢
  have c1 : τ₁ (z + (k₀ + (k + k'))) = τ₁ (z + k') := by
    rw [show z + (k₀ + (k + k')) = (z + k') + (k₀ + k) by abel]
    exact h₁ _ _ (K₁.add_mem hk₀.2 hk.2)
  have c2 : τ₁ (k₀ + (k + k')) = τ₁ k' := by
    rw [show k₀ + (k + k') = k' + (k₀ + k) by abel]
    exact h₁ _ _ (K₁.add_mem hk₀.2 hk.2)
  rw [c1, c2]
  exact key k hk k' hk' hpP z hz

omit [FiniteDimensional (ZMod 2) V] in
/-- Option B for the second block: `(B, (B ⊓ K₂) ⊔ (P ⊓ K₁))` is an affine radical of `τ₂`. -/
lemma isAffRad_optB {τ₁ τ₂ : V → ZMod 2} {K₁ K₂ B P : Submodule (ZMod 2) V}
    (h₁ : IsInv τ₁ K₁) (h₂ : IsInv τ₂ K₂) (z₁ : τ₁ 0 = 0)
    (hr : IsAffRad (τ₁ + τ₂) B P) :
    IsAffRad τ₂ B ((B ⊓ K₂) ⊔ (P ⊓ K₁)) := by
  refine ⟨sup_le inf_le_left (inf_le_left.trans hr.1), ?_⟩
  intro x hx q hq
  obtain ⟨k, hk, p, hp, rfl⟩ := Submodule.mem_sup.1 hq
  have e := hr.2 x hx p hp.1
  simp only [Pi.add_apply] at e
  have b1 : τ₁ (x + p) = τ₁ x := h₁ _ p hp.2
  have b2 : τ₁ p = 0 := by
    have := h₁ 0 p hp.2; rw [zero_add] at this; rw [this, z₁]
  rw [b1, b2] at e
  rw [show x + (k + p) = (x + p) + k by abel, h₂ _ k hk.2, add_comm k p, h₂ _ k hk.2]
  linear_combination e

/-- **Subadditivity of the affine-radical bound.** -/
theorem affBound_add {τ₁ τ₂ : V → ZMod 2} {K₁ K₂ : Submodule (ZMod 2) V} {c₁ c₂ : ℕ}
    (h₁ : IsInv τ₁ K₁) (h₂ : IsInv τ₂ K₂) (z₁ : τ₁ 0 = 0) (z₂ : τ₂ 0 = 0)
    (hb₁ : AffBound τ₁ K₁ c₁) (hb₂ : AffBound τ₂ K₂ c₂) :
    AffBound (τ₁ + τ₂) (K₁ ⊓ K₂) (c₁ + c₂) := by
  intro B P hr0
  set M := B ⊓ K₁ ⊓ K₂ with hM
  set P₀ := P ⊔ M with hP₀
  have hr : IsAffRad (τ₁ + τ₂) B P₀ := isAffRad_sup_M h₁ h₂ hr0
  have hPP₀ : finrank (ZMod 2) P ≤ finrank (ZMod 2) P₀ := fr_mono le_sup_left
  have hMP : M ≤ P₀ := le_sup_right
  have hBK : B ⊓ (K₁ ⊓ K₂) = M := by rw [hM, inf_assoc]
  rw [hBK]
  have A := hb₁ _ _ (isAffRad_optA h₁ h₂ z₂ hr)
  have Bb := hb₂ _ _ (isAffRad_optB h₁ h₂ z₁ hr)
  set K₁' := B ⊓ K₁
  set K₂' := B ⊓ K₂
  set N := K₁' ⊔ K₂'
  -- simplify intersections
  have hP₀B : P₀ ≤ B := hr.1
  have i1 : (N ⊔ P₀) ⊓ K₁ = K₁' := by
    apply le_antisymm
    · exact le_inf (inf_le_left.trans (sup_le (sup_le inf_le_left inf_le_left) hP₀B)) inf_le_right
    · exact le_inf (le_sup_left.trans le_sup_left) inf_le_right
  have i2 : B ⊓ K₂ = K₂' := rfl
  have i3 : K₁' ⊓ (P₀ ⊓ N) = P₀ ⊓ K₁ := by
    apply le_antisymm
    · exact le_inf (inf_le_right.trans inf_le_left) (inf_le_left.trans inf_le_right)
    · exact le_inf (le_inf (inf_le_left.trans hP₀B) inf_le_right)
        (le_inf inf_le_left ((le_inf (inf_le_left.trans hP₀B) inf_le_right).trans le_sup_left))
  have i4 : K₂' ⊓ (P₀ ⊓ K₁) = M := by
    apply le_antisymm
    · exact le_inf (le_inf (inf_le_left.trans inf_le_left) (inf_le_right.trans inf_le_right))
        (inf_le_left.trans inf_le_right)
    · exact le_inf (le_inf (inf_le_left.trans inf_le_left) inf_le_right)
        (le_inf hMP (inf_le_left.trans inf_le_right))
  have i5 : K₁' ⊓ K₂' = M := by
    apply le_antisymm
    · exact le_inf (inf_le_left) (inf_le_right.trans inf_le_right)
    · exact le_inf inf_le_left (le_inf (inf_le_left.trans inf_le_left) inf_le_right)
  try rw [i1] at A
  try rw [i2] at Bb
  have f1 := fr_sup N P₀
  have f2 := fr_sup K₁' (P₀ ⊓ N)
  have f3 := fr_sup K₂' (P₀ ⊓ K₁)
  have f4 := fr_sup K₁' K₂'
  rw [i3] at f2
  rw [i4] at f3
  rw [i5] at f4
  have g1 : finrank (ZMod 2) (P₀ ⊓ N : Submodule _ V) = finrank (ZMod 2) (N ⊓ P₀ : Submodule _ V) := by
    rw [inf_comm]
  have eN : finrank (ZMod 2) N = finrank (ZMod 2) (K₁' ⊔ K₂' : Submodule _ V) := rfl
  have hK1B : finrank (ZMod 2) K₂' ≤ finrank (ZMod 2) B := fr_mono inf_le_left
  have hPK1 : finrank (ZMod 2) (P₀ ⊓ K₁ : Submodule _ V) ≤ finrank (ZMod 2) P₀ :=
    fr_mono inf_le_left
  omega

/-- `dim (B.map π) + dim (B ⊓ ker π) = dim B`. -/
lemma finrank_map_add_inf_ker {V' : Type*} [AddCommGroup V'] [Module (ZMod 2) V']
    [FiniteDimensional (ZMod 2) V'] (π : V →ₗ[ZMod 2] V') (B : Submodule (ZMod 2) V) :
    finrank (ZMod 2) (B.map π) + finrank (ZMod 2) (B ⊓ LinearMap.ker π : Submodule _ V) =
      finrank (ZMod 2) B := by
  have h := LinearMap.finrank_range_add_finrank_ker (π.domRestrict B)
  rw [LinearMap.range_domRestrict, LinearMap.ker_domRestrict] at h
  have e := LinearEquiv.finrank_eq (Submodule.equivMapOfInjective B.subtype
    B.injective_subtype ((LinearMap.ker π).comap B.subtype))
  rw [Submodule.map_comap_subtype] at e
  omega

/-- **Transport along a linear map.** If `τ = τ' ∘ π` and `τ'` satisfies the bound with trivial
invariance subspace, then `τ` satisfies it with invariance subspace `ker π`. -/
theorem affBound_of_comp {V' : Type*} [AddCommGroup V'] [Module (ZMod 2) V']
    [FiniteDimensional (ZMod 2) V'] (π : V →ₗ[ZMod 2] V') (τ' : V' → ZMod 2) {c : ℕ}
    (h : AffBound τ' ⊥ c) : AffBound (fun x => τ' (π x)) (LinearMap.ker π) c := by
  intro B P hr
  have hr' : IsAffRad τ' (B.map π) (P.map π) := by
    refine ⟨Submodule.map_mono hr.1, ?_⟩
    rintro _ ⟨x, hx, rfl⟩ _ ⟨p, hp, rfl⟩
    rw [← map_add]
    exact hr.2 x hx p hp
  have hb := h _ _ hr'
  rw [inf_bot_eq, finrank_bot] at hb
  have e1 := finrank_map_add_inf_ker π B
  have e2 := finrank_map_add_inf_ker π P
  have e3 : finrank (ZMod 2) (P ⊓ LinearMap.ker π : Submodule _ V) ≤
      finrank (ZMod 2) (B ⊓ LinearMap.ker π : Submodule _ V) :=
    fr_mono (inf_le_inf_right _ hr.1)
  omega

/-- A function vanishing at `0` that is invariant under everything satisfies the trivial bound
`AffBound τ ⊤ 0`. -/
lemma affBound_top (τ : V → ZMod 2) : AffBound τ ⊤ 0 := by
  intro B P hr
  rw [inf_top_eq]
  have := fr_mono hr.1
  omega

/-- **Iterated subadditivity.** -/
theorem affBound_sum {ι : Type*} (s : Finset ι) (τ : ι → V → ZMod 2)
    (K : ι → Submodule (ZMod 2) V) (c : ι → ℕ)
    (hinv : ∀ i ∈ s, IsInv (τ i) (K i)) (hz : ∀ i ∈ s, τ i 0 = 0)
    (hb : ∀ i ∈ s, AffBound (τ i) (K i) (c i)) :
    AffBound (∑ i ∈ s, τ i) (⨅ i ∈ s, K i) (∑ i ∈ s, c i) := by
  classical
  induction s using Finset.induction_on with
  | empty =>
    simp only [Finset.sum_empty, Finset.notMem_empty, iInf_of_empty, iInf_top]
    have := affBound_top (V := V) (0 : V → ZMod 2)
    simpa using this
  | insert a s ha ih =>
    rw [Finset.sum_insert ha, Finset.sum_insert ha]
    have hK : (⨅ i ∈ insert a s, K i) = K a ⊓ ⨅ i ∈ s, K i := by
      rw [Finset.iInf_insert]
    rw [hK]
    have ih' := ih (fun i hi => hinv i (Finset.mem_insert_of_mem hi))
      (fun i hi => hz i (Finset.mem_insert_of_mem hi))
      (fun i hi => hb i (Finset.mem_insert_of_mem hi))
    have hinvs : IsInv (∑ i ∈ s, τ i) (⨅ i ∈ s, K i) := by
      intro x k hk
      simp only [Finset.sum_apply]
      refine Finset.sum_congr rfl (fun i hi => ?_)
      exact hinv i (Finset.mem_insert_of_mem hi) x k
        ((Submodule.mem_iInf _).1 ((Submodule.mem_iInf _).1 hk i) hi)
    have hzs : (∑ i ∈ s, τ i) 0 = 0 := by
      simp only [Finset.sum_apply]
      exact Finset.sum_eq_zero (fun i hi => hz i (Finset.mem_insert_of_mem hi))
    exact affBound_add (hinv a (Finset.mem_insert_self a s)) hinvs
      (hz a (Finset.mem_insert_self a s)) hzs (hb a (Finset.mem_insert_self a s)) ih'

/-- **Consequence for a vanishing sum.** If the block contributions sum to zero everywhere and the
invariance subspaces meet trivially, then `2 dim V ≤ ∑ cᵢ`. -/
theorem two_finrank_le_of_sum_zero {ι : Type*} (s : Finset ι) (τ : ι → V → ZMod 2)
    (K : ι → Submodule (ZMod 2) V) (c : ι → ℕ)
    (hinv : ∀ i ∈ s, IsInv (τ i) (K i)) (hz : ∀ i ∈ s, τ i 0 = 0)
    (hb : ∀ i ∈ s, AffBound (τ i) (K i) (c i))
    (hsum : ∀ x, ∑ i ∈ s, τ i x = 0) (hK : (⨅ i ∈ s, K i) = ⊥) :
    2 * finrank (ZMod 2) V ≤ ∑ i ∈ s, c i := by
  have h := affBound_sum s τ K c hinv hz hb ⊤ ⊤ ⟨le_rfl, fun x _ p _ => by
    simp only [Finset.sum_apply, hsum, add_zero]⟩
  rw [hK, inf_bot_eq, finrank_bot, finrank_top] at h
  omega

/-- **Splitting off a subspace.** A complement of `K ⊆ F₂^r`, with a basis map `ι` and the
projection `π` along `K`. -/
lemma exists_split {r : ℕ} (K : Submodule (ZMod 2) (Fin r → ZMod 2)) :
    ∃ (r0 : ℕ) (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2))
      (π : (Fin r → ZMod 2) →ₗ[ZMod 2] (Fin r0 → ZMod 2)),
      Function.Injective ι ∧ (∀ a, ι a ∈ K → ι a = 0) ∧ LinearMap.ker π = K ∧
        (∀ y, π (ι y) = y) ∧ ∀ a, a - ι (π a) ∈ K := by
  obtain ⟨C, hKC⟩ := K.exists_isCompl
  let bC : Module.Basis (Fin (finrank (ZMod 2) C)) (ZMod 2) C :=
    Module.finBasisOfFinrankEq (ZMod 2) C rfl
  let ι : (Fin (finrank (ZMod 2) C) → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2) :=
    C.subtype ∘ₗ bC.equivFun.symm.toLinearMap
  let π : (Fin r → ZMod 2) →ₗ[ZMod 2] (Fin (finrank (ZMod 2) C) → ZMod 2) :=
    bC.equivFun.toLinearMap ∘ₗ C.linearProjOfIsCompl K hKC.symm
  have hπι : ∀ y, π (ι y) = y := by
    intro y
    have : C.linearProjOfIsCompl K hKC.symm (ι y) = bC.equivFun.symm y :=
      Submodule.linearProjOfIsCompl_apply_left hKC.symm (bC.equivFun.symm y)
    simp only [π, LinearMap.comp_apply, LinearEquiv.coe_coe, this,
      LinearEquiv.apply_symm_apply]
  have hker : LinearMap.ker π = K := by
    simp only [π, LinearEquiv.ker_comp]
    exact Submodule.ker_projectionOnto hKC.symm
  refine ⟨_, ι, π, ?_, ?_, hker, hπι, ?_⟩
  · intro x y hxy
    have := congrArg π hxy
    rwa [hπι, hπι] at this
  · intro a ha
    have hC : ι a ∈ C := (bC.equivFun.symm a).2
    have : ι a ∈ K ⊓ C := ⟨ha, hC⟩
    rw [hKC.inf_eq_bot] at this
    exact this
  · intro a
    rw [← hker, LinearMap.mem_ker, map_sub, hπι, sub_self]

end R29
end B905.LatticeL
