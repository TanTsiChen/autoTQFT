import B905L_R13_Refl

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 13 (part 5): every involutive isometry of `E8` is conjugate to one of twelve models

The models are `± s_C` with `C` one of the six configurations of mutually orthogonal roots
`[]`, `[α₀]`, `[α₀, α₁]`, `[α₀, α₁, α₂]`, `[α₀, α₁, α₂, α₃]`, `[α₀, α₁, α₂, α₃']`.
The proof peels roots off the `(−1)`-eigenlattice (`exists_neg_root`) and moves each new root to
a standard one by an explicit word of at most two reflections in roots orthogonal to the roots
already found; the tables of words are checked by `decide` (kernel reduction).
-/

open Matrix

namespace B905.LatticeL
namespace R13

open K11

/-! ### List computations -/

def E8L : List (List ℤ) :=
  [[2, 0, -1, 0, 0, 0, 0, 0], [0, 2, 0, -1, 0, 0, 0, 0], [-1, 0, 2, -1, 0, 0, 0, 0],
   [0, -1, -1, 2, -1, 0, 0, 0], [0, 0, 0, -1, 2, -1, 0, 0], [0, 0, 0, 0, -1, 2, -1, 0],
   [0, 0, 0, 0, 0, -1, 2, -1], [0, 0, 0, 0, 0, 0, -1, 2]]

/-- `xᵀ E8 y` on lists. -/
def ipL (x y : List ℤ) : ℤ := dotL x (E8L.map (fun row => dotL row y))

/-- The reflection on lists. -/
def reflL (g x : List ℤ) : List ℤ :=
  List.ofFn (fun i : Fin 8 => x.getD i 0 - ipL x g * g.getD i 0)

/-- Apply a word of reflections. -/
def applyW (w : List (List ℤ)) (t : List ℤ) : List ℤ := w.foldr reflL t

lemma ipL_ofFn (x y : Fin 8 → ℤ) : ipL (List.ofFn x) (List.ofFn y) = x ⬝ᵥ (E8 *ᵥ y) := by
  simp [ipL, E8L, dotL, List.ofFn_succ, E8, mulVec, dotProduct, Fin.sum_univ_eight]
  ring

lemma getD_ofFn (x : Fin 8 → ℤ) (i : Fin 8) : (List.ofFn x).getD i 0 = x i := by
  rw [List.getD_eq_getElem?_getD, List.getElem?_ofFn]
  simp

lemma reflL_ofFn (g x : Fin 8 → ℤ) :
    reflL (List.ofFn g) (List.ofFn x) = List.ofFn (reflM g *ᵥ x) := by
  unfold reflL
  rw [ipL_ofFn, reflM_mulVec]
  congr 1
  funext i
  rw [getD_ofFn, getD_ofFn]
  simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul]

lemma applyW_ofFn (w : List (Fin 8 → ℤ)) (t : Fin 8 → ℤ) :
    applyW (w.map List.ofFn) (List.ofFn t) = List.ofFn (wordM w *ᵥ t) := by
  induction w with
  | nil => simp [applyW, wordM]
  | cons g w ih =>
    simp only [applyW, List.map_cons, List.foldr_cons] at ih ⊢
    rw [ih, reflL_ofFn, wordM, mulVec_mulVec]

lemma unpack_length : ∀ k n, (unpack k n).length = k
  | 0, _ => rfl
  | k + 1, n => by simp [unpack, unpack_length k]

lemma ofFn_vec8 (l : List ℤ) (hl : l.length = 8) : List.ofFn (vec8 l) = l := by
  apply List.ext_getElem
  · simp [hl]
  · intro n h1 h2
    simp only [List.getElem_ofFn, vec8]
    rw [List.getD_eq_getElem?_getD, List.getElem?_eq_getElem h2]
    rfl

lemma ofFn_vec8_unpack (n : ℕ) : List.ofFn (vec8 (unpack 8 n)) = unpack 8 n :=
  ofFn_vec8 _ (unpack_length 8 n)

/-- The check of a table of words for one stage. -/
def checkStage (CL tsL : List (List ℤ)) (tab : List (ℕ × List ℕ)) : Bool :=
  R0P.all (fun n =>
    !(CL.all (fun γ => ipL (unpack 8 n) γ == 0)) ||
    tab.any (fun e => decide (e.1 < tsL.length) &&
      (e.2.map (unpack 8)).all (fun g => ipL g g == 2 && CL.all (fun γ => ipL g γ == 0)) &&
      applyW (e.2.map (unpack 8)) (tsL.getD e.1 []) == unpack 8 n))

lemma root_in_R0P (δ : Fin 8 → ℤ) (hδ : δ ⬝ᵥ (E8 *ᵥ δ) = 2) :
    ∃ n ∈ R0P, vec8 (unpack 8 n) = δ := by
  have h := (mem_rootE8 δ).2 hδ
  unfold rootE8 at h
  rw [List.mem_toFinset] at h
  obtain ⟨n, hn, e⟩ := List.mem_map.1 h
  exact ⟨n, hn, e⟩

theorem checkStage_sound (C ts : List (Fin 8 → ℤ)) (tab : List (ℕ × List ℕ))
    (h : checkStage (C.map List.ofFn) (ts.map List.ofFn) tab = true)
    (δ : Fin 8 → ℤ) (hδ : δ ⬝ᵥ (E8 *ᵥ δ) = 2) (hperp : ∀ γ ∈ C, δ ⬝ᵥ (E8 *ᵥ γ) = 0) :
    ∃ t ∈ ts, ∃ w : List (Fin 8 → ℤ),
      (∀ g ∈ w, g ⬝ᵥ (E8 *ᵥ g) = 2 ∧ ∀ γ ∈ C, g ⬝ᵥ (E8 *ᵥ γ) = 0) ∧ wordM w *ᵥ t = δ := by
  obtain ⟨n, hn, rfl⟩ := root_in_R0P δ hδ
  have hc := List.all_eq_true.1 h n hn
  have hx : unpack 8 n = List.ofFn (vec8 (unpack 8 n)) := (ofFn_vec8_unpack n).symm
  have hperpL : (C.map List.ofFn).all (fun γ => ipL (unpack 8 n) γ == 0) = true := by
    rw [List.all_eq_true]
    intro γL hγL
    obtain ⟨γ, hγ, rfl⟩ := List.mem_map.1 hγL
    rw [hx, ipL_ofFn, hperp γ hγ]
    rfl
  rw [hperpL] at hc
  simp only [Bool.not_true, Bool.false_or] at hc
  obtain ⟨e, -, he⟩ := List.any_eq_true.1 hc
  simp only [Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq] at he
  obtain ⟨⟨hlt, hw⟩, happ⟩ := he
  set w : List (Fin 8 → ℤ) := e.2.map (fun m => vec8 (unpack 8 m)) with hwdef
  have hwL : e.2.map (unpack 8) = w.map List.ofFn := by
    rw [hwdef, List.map_map]
    apply List.map_congr_left
    intro m _
    exact (ofFn_vec8_unpack m).symm
  rw [List.length_map] at hlt
  refine ⟨ts[e.1], List.getElem_mem hlt, w, ?_, ?_⟩
  · intro g hg
    obtain ⟨m, hm, rfl⟩ := List.mem_map.1 hg
    have hgm := List.all_eq_true.1 hw (unpack 8 m) (List.mem_map.2 ⟨m, hm, rfl⟩)
    simp only [Bool.and_eq_true, beq_iff_eq, List.all_eq_true] at hgm
    obtain ⟨h1, h2⟩ := hgm
    refine ⟨?_, ?_⟩
    · rw [← ipL_ofFn, ofFn_vec8_unpack]; exact h1
    · intro γ hγ
      have := h2 (List.ofFn γ) (List.mem_map.2 ⟨γ, hγ, rfl⟩)
      rw [← ipL_ofFn, ofFn_vec8_unpack]; exact this
  · have ht : (ts.map List.ofFn).getD e.1 [] = List.ofFn ts[e.1] := by
      rw [List.getD_eq_getElem?_getD, List.getElem?_map, List.getElem?_eq_getElem hlt]
      rfl
    rw [hwL, ht, applyW_ofFn, hx] at happ
    exact List.ofFn_injective happ

/-! ### The standard roots and configurations -/

def α0 : Fin 8 → ℤ := ![1, 0, 0, 0, 0, 0, 0, 0]
def α1 : Fin 8 → ℤ := ![0, 1, 0, 0, 0, 0, 0, 0]
def α2 : Fin 8 → ℤ := ![0, 0, 0, 0, 1, 0, 0, 0]
def α3 : Fin 8 → ℤ := ![0, 0, 0, 0, 0, 0, 1, 0]
def α3' : Fin 8 → ℤ := ![-1, -1, -2, -2, -1, 0, 0, 0]

def tab1 : List (ℕ × List ℕ) := [
  (0, []), (0, [1985230166]), (0, [1985230182]), (0, [1985234278]), (0, [1985299814]),
  (0, [1986348390]), (0, [2003125606]), (0, [2271561062]), (0, [1985230167]),
  (0, [1985230183]), (0, [1985234279]), (0, [1985299815]), (0, [1986348391]),
  (0, [2003125607]), (0, [2271561063]), (0, [1986422647]), (0, [2003199863]),
  (0, [2271635319]), (0, [2004248439]), (0, [2272683895]), (0, [2289461111]),
  (0, [2004313975]), (0, [2272749431]), (0, [2289526647]), (0, [2290575223]),
  (0, [2004318071]), (0, [2272753527]), (0, [2289530743]), (0, [2290579319]),
  (0, [2290644855]), (0, [2004318087]), (0, [2272753543]), (0, [2289530759]),
  (0, [2290579335]), (0, [2290644871]), (0, [2290648967]), (0, [2290649223]),
  (0, [1986422648]), (0, [2003199864]), (0, [2271635320]), (0, [2004248440]),
  (0, [2272683896]), (0, [2289461112]), (0, [2004313976]), (0, [2272749432]),
  (0, [2289526648]), (0, [2290575224]), (0, [2004318072]), (0, [2272753528]),
  (0, [2289530744]), (0, [2290579320]), (0, [2290644856]), (0, [2004318088]),
  (0, [2272753544]), (0, [2289530760]), (0, [2290579336]), (0, [2290644872]),
  (0, [2290648968]), (0, [1985230167, 1985230166]), (0, [1985230183, 1985230166]),
  (0, [1985234279, 1985230166]), (0, [1985299815, 1985230166]),
  (0, [1986348391, 1985230166]), (0, [2003125607, 1985230166]),
  (0, [2271561063, 1985230166]), (0, [2004318087, 1985230166]),
  (0, [2272753543, 1985230166]), (0, [2289530759, 1985230166]),
  (0, [2290579335, 1985230166]), (0, [2290644871, 1985230166]),
  (0, [2290648967, 1985230166]), (0, [2290649223, 1985230166]),
  (0, [1986422648, 1985230166]), (0, [2003199864, 1985230166]),
  (0, [2271635320, 1985230166]), (0, [2004248440, 1985230166]),
  (0, [2272683896, 1985230166]), (0, [2289461112, 1985230166]),
  (0, [2004313976, 1985230166]), (0, [2272749432, 1985230166]),
  (0, [2289526648, 1985230166]), (0, [2290575224, 1985230166]),
  (0, [2004318072, 1985230166]), (0, [2272753528, 1985230166]),
  (0, [2289530744, 1985230166]), (0, [2290579320, 1985230166]),
  (0, [2290644856, 1985230166]), (0, [1985230167, 1985230182]),
  (0, [1985230183, 1985230182]), (0, [1985234279, 1985230182]),
  (0, [1985299815, 1985230182]), (0, [1986348391, 1985230182]),
  (0, [2003125607, 1985230182]), (0, [2271561063, 1985230182]),
  (0, [2290648967, 1985230182]), (0, [2290649223, 1985230182]),
  (0, [1986422648, 1985230182]), (0, [2003199864, 1985230182]),
  (0, [2271635320, 1985230182]), (0, [2004248440, 1985230182]),
  (0, [2272683896, 1985230182]), (0, [2289461112, 1985230182]),
  (0, [2004313976, 1985230182]), (0, [2272749432, 1985230182]),
  (0, [2289526648, 1985230182]), (0, [2290575224, 1985230182]),
  (0, [1985230167, 1985234278]), (0, [1985230183, 1985234278]),
  (0, [1985234279, 1985234278]), (0, [1985299815, 1985234278]),
  (0, [1986348391, 1985234278]), (0, [2003125607, 1985234278]),
  (0, [2271561063, 1985234278]), (0, [2290649223, 1985234278]),
  (0, [1986422648, 1985234278]), (0, [2003199864, 1985234278]),
  (0, [2271635320, 1985234278]), (0, [2004248440, 1985234278]),
  (0, [2272683896, 1985234278]), (0, [2289461112, 1985234278]),
  (0, [1985230167, 1985299814]), (0, [1985230183, 1985299814]),
  (0, [1985234279, 1985299814]), (0, [1985299815, 1985299814]),
  (0, [1986348391, 1985299814]), (0, [2003125607, 1985299814]),
  (0, [2271561063, 1985299814]), (0, [2290649223, 1985299814]),
  (0, [1986422648, 1985299814]), (0, [2003199864, 1985299814]),
  (0, [2271635320, 1985299814]), (0, [1985230167, 1986348390]),
  (0, [1985230183, 1986348390]), (0, [1985234279, 1986348390]),
  (0, [1985299815, 1986348390]), (0, [1986348391, 1986348390]),
  (0, [2003125607, 1986348390]), (0, [2271561063, 1986348390]),
  (0, [2290649223, 1986348390]), (0, [1986422648, 1986348390]),
  (0, [1985230167, 2003125606]), (0, [1985230183, 2003125606]),
  (0, [1985234279, 2003125606]), (0, [1985299815, 2003125606]),
  (0, [1986348391, 2003125606]), (0, [2003125607, 2003125606]),
  (0, [2271561063, 2003125606]), (0, [2290649223, 2003125606]),
  (0, [1985230167, 2271561062]), (0, [1985230183, 2271561062]),
  (0, [1985234279, 2271561062]), (0, [1985299815, 2271561062]),
  (0, [1986348391, 2271561062]), (0, [2003125607, 2271561062]),
  (0, [2271561063, 2271561062]), (0, [2290649223, 2271561062]),
  (0, [1986422647, 1985230167]), (0, [2003199863, 1985230167]),
  (0, [2271635319, 1985230167]), (0, [2004248439, 1985230167]),
  (0, [2272683895, 1985230167]), (0, [2289461111, 1985230167]),
  (0, [2004313975, 1985230167]), (0, [2272749431, 1985230167]),
  (0, [2289526647, 1985230167]), (0, [2290575223, 1985230167]),
  (0, [2004318071, 1985230167]), (0, [2272753527, 1985230167]),
  (0, [2289530743, 1985230167]), (0, [2290579319, 1985230167]),
  (0, [2290644855, 1985230167]), (0, [2004318088, 1985230167]),
  (0, [2272753544, 1985230167]), (0, [2289530760, 1985230167]),
  (0, [2290579336, 1985230167]), (0, [2290644872, 1985230167]),
  (0, [2290648968, 1985230167]), (0, [1986422647, 1985230183]),
  (0, [2003199863, 1985230183]), (0, [2271635319, 1985230183]),
  (0, [2004248439, 1985230183]), (0, [2272683895, 1985230183]),
  (0, [2289461111, 1985230183]), (0, [2004313975, 1985230183]),
  (0, [2272749431, 1985230183]), (0, [2289526647, 1985230183]),
  (0, [2290575223, 1985230183]), (0, [2290648968, 1985230183]),
  (0, [1986422647, 1985234279]), (0, [2003199863, 1985234279]),
  (0, [2271635319, 1985234279]), (0, [2004248439, 1985234279]),
  (0, [2272683895, 1985234279]), (0, [2289461111, 1985234279]),
  (0, [1986422647, 1985299815]), (0, [2003199863, 1985299815]),
  (0, [2271635319, 1985299815]), (0, [1986422647, 1986348391]),
  (0, [2290649223, 1986422647]), (0, [1986422648, 1986422647]),
  (0, [2290649223, 2003199863]), (0, [2003199864, 2003199863]),
  (0, [2290649223, 2271635319]), (0, [2271635320, 2271635319]),
  (0, [2290649223, 2004248439]), (0, [2004248440, 2004248439]),
  (0, [2290649223, 2272683895]), (0, [2272683896, 2272683895]),
  (0, [2290649223, 2289461111]), (0, [2289461112, 2289461111]),
  (0, [2290649223, 2004313975]), (0, [2004313976, 2004313975]),
  (0, [2290649223, 2272749431]), (0, [2272749432, 2272749431]),
  (0, [2290649223, 2289526647]), (0, [2289526648, 2289526647]),
  (0, [2290649223, 2290575223]), (0, [2290575224, 2290575223]),
  (0, [2290649223, 2004318071]), (0, [2004318072, 2004318071]),
  (0, [2290649223, 2272753527]), (0, [2272753528, 2272753527]),
  (0, [2290649223, 2289530743]), (0, [2289530744, 2289530743]),
  (0, [2290649223, 2290579319]), (0, [2290579320, 2290579319]),
  (0, [2290649223, 2290644855]), (0, [2290644856, 2290644855]),
  (0, [2290649223, 2004318087]), (0, [2004318088, 2004318087]),
  (0, [2290649223, 2272753543]), (0, [2272753544, 2272753543]),
  (0, [2290649223, 2289530759]), (0, [2289530760, 2289530759]),
  (0, [2290649223, 2290579335]), (0, [2290579336, 2290579335]),
  (0, [2290649223, 2290644871]), (0, [2290644872, 2290644871]),
  (0, [2290649223, 2290648967]), (0, [2290648968, 2290648967])]

def tab2 : List (ℕ × List ℕ) := [
  (0, []), (0, [1985229910]), (0, [1985229926]), (0, [1985304167]), (0, [1986352743]),
  (0, [2003129959]), (0, [2271565415]), (0, [1986418279]), (0, [2003195495]),
  (0, [2271630951]), (0, [2004244071]), (0, [2272679527]), (0, [2289456743]),
  (0, [1985304183]), (0, [1986352759]), (0, [2003129975]), (0, [2271565431]),
  (0, [1986418295]), (0, [2003195511]), (0, [2271630967]), (0, [2004244087]),
  (0, [2272679543]), (0, [2289456759]), (0, [2004318328]), (0, [2272753784]),
  (0, [2289531000]), (0, [2290579576]), (0, [2290645112]), (0, [2290649208]),
  (0, [2004318344]), (0, [2272753800]), (0, [2289531016]), (0, [2290579592]),
  (0, [2290645128]), (0, [1985229926, 1985229910]), (0, [1985304183, 1985229910]),
  (0, [1986352759, 1985229910]), (0, [2003129975, 1985229910]),
  (0, [2271565431, 1985229910]), (0, [1986418295, 1985229910]),
  (0, [2003195511, 1985229910]), (0, [2271630967, 1985229910]),
  (0, [2004244087, 1985229910]), (0, [2272679543, 1985229910]),
  (0, [2289456759, 1985229910]), (0, [2004318328, 1985229910]),
  (0, [2272753784, 1985229910]), (0, [2289531000, 1985229910]),
  (0, [2290579576, 1985229910]), (0, [2290645112, 1985229910]),
  (0, [2290649208, 1985229910]), (0, [1985304167, 1985229926]),
  (0, [1986352743, 1985229926]), (0, [2003129959, 1985229926]),
  (0, [2271565415, 1985229926]), (0, [1986418279, 1985229926]),
  (0, [2003195495, 1985229926]), (0, [2271630951, 1985229926]),
  (0, [2004244071, 1985229926]), (0, [2272679527, 1985229926]),
  (0, [2289456743, 1985229926]), (0, [2004318344, 1985229926]),
  (0, [2272753800, 1985229926]), (0, [2289531016, 1985229926]),
  (0, [2290579592, 1985229926]), (0, [2290645128, 1985229926]),
  (0, [1985304183, 1985304167]), (0, [1986352759, 1985304167]),
  (0, [2003129975, 1985304167]), (0, [2271565431, 1985304167]),
  (0, [1986418295, 1985304167]), (0, [2003195511, 1985304167]),
  (0, [2271630967, 1985304167]), (0, [2290579576, 1985304167]),
  (0, [2290645112, 1985304167]), (0, [2290649208, 1985304167]),
  (0, [1985304183, 1986352743]), (0, [1986352759, 1986352743]),
  (0, [2003129975, 1986352743]), (0, [2271565431, 1986352743]),
  (0, [1986418295, 1986352743]), (0, [2290645112, 1986352743]),
  (0, [2290649208, 1986352743]), (0, [1985304183, 2003129959]),
  (0, [1986352759, 2003129959]), (0, [2003129975, 2003129959]),
  (0, [2271565431, 2003129959]), (0, [2290645112, 2003129959]),
  (0, [2290649208, 2003129959]), (0, [1985304183, 2271565415]),
  (0, [1986352759, 2271565415]), (0, [2003129975, 2271565415]),
  (0, [2271565431, 2271565415]), (0, [2290645112, 2271565415]),
  (0, [2290649208, 2271565415]), (0, [1985304183, 1986418279]),
  (0, [1986352759, 1986418279]), (0, [1986418295, 1986418279]),
  (0, [2290649208, 1986418279]), (0, [1985304183, 2003195495]),
  (0, [2003195511, 2003195495]), (0, [2290649208, 2003195495]),
  (0, [1985304183, 2271630951]), (0, [2271630967, 2271630951]),
  (0, [2290649208, 2271630951]), (0, [2004244087, 2004244071]),
  (0, [2290649208, 2004244071]), (0, [2272679543, 2272679527]),
  (0, [2290649208, 2272679527]), (0, [2289456759, 2289456743]),
  (0, [2290649208, 2289456743]), (0, [2290579592, 1985304183]),
  (0, [2290645128, 1985304183]), (0, [2290645128, 1986352759]),
  (0, [2290645128, 2003129975]), (0, [2290645128, 2271565431]),
  (0, [2290649208, 2004318328]), (0, [2004318344, 2004318328]),
  (0, [2290649208, 2272753784]), (0, [2272753800, 2272753784]),
  (0, [2290649208, 2289531000]), (0, [2289531016, 2289531000]),
  (0, [2290649208, 2290579576]), (0, [2290579592, 2290579576]),
  (0, [2290649208, 2290645112]), (0, [2290645128, 2290645112])]

def tab3 : List (ℕ × List ℕ) := [
  (0, []), (0, [1985160278]), (0, [1985225814]), (0, [1985234535]), (0, [1985300071]),
  (0, [2004248183]), (0, [2272683639]), (0, [2289460855]), (0, [2004313719]),
  (0, [2272749175]), (0, [2289526391]), (0, [2004322440]), (0, [2272757896]),
  (0, [2289535112]), (0, [2290583688]), (0, [2004387976]), (0, [2272823432]),
  (0, [2289600648]), (0, [1985225814, 1985160278]), (0, [1985300071, 1985160278]),
  (0, [2004313719, 1985160278]), (0, [2272749175, 1985160278]),
  (0, [2289526391, 1985160278]), (0, [2004322440, 1985160278]),
  (0, [2272757896, 1985160278]), (0, [2289535112, 1985160278]),
  (0, [2290583688, 1985160278]), (0, [1985234535, 1985225814]),
  (0, [2004248183, 1985225814]), (0, [2272683639, 1985225814]),
  (0, [2289460855, 1985225814]), (0, [2004387976, 1985225814]),
  (0, [2272823432, 1985225814]), (0, [2289600648, 1985225814]),
  (0, [1985300071, 1985234535]), (0, [2290583688, 1985234535]),
  (0, [2004313719, 2004248183]), (0, [2272749175, 2004248183]),
  (0, [2289526391, 2004248183]), (0, [2272757896, 2004248183]),
  (0, [2289535112, 2004248183]), (0, [2290583688, 2004248183]),
  (0, [2004313719, 2272683639]), (0, [2272749175, 2272683639]),
  (0, [2289526391, 2272683639]), (0, [2289535112, 2272683639]),
  (0, [2290583688, 2272683639]), (0, [2004313719, 2289460855]),
  (0, [2272749175, 2289460855]), (0, [2289526391, 2289460855]),
  (0, [2290583688, 2289460855]), (0, [2272823432, 2004313719]),
  (0, [2289600648, 2004313719]), (0, [2289600648, 2272749175]),
  (0, [2290583688, 2004322440]), (0, [2004387976, 2004322440]),
  (0, [2290583688, 2272757896]), (0, [2272823432, 2272757896]),
  (0, [2290583688, 2289535112]), (0, [2289600648, 2289535112])]

def tab4 : List (ℕ × List ℕ) := [
  (0, []), (0, [1967334486]), (0, [1984111702]), (0, [1986348647]), (0, [2003125863]),
  (0, [1986422391]), (0, [2003199607]), (0, [2005436552]), (0, [2273872008]),
  (0, [2022213768]), (0, [1984111702, 1967334486]), (0, [2003125863, 1967334486]),
  (0, [2003199607, 1967334486]), (0, [2005436552, 1967334486]),
  (0, [2273872008, 1967334486]), (0, [1986348647, 1984111702]),
  (0, [1986422391, 1984111702]), (0, [2022213768, 1984111702]),
  (0, [2003125863, 1986348647]), (0, [2273872008, 1986348647]),
  (0, [2003199607, 1986422391]), (0, [2273872008, 1986422391]),
  (0, [2273872008, 2005436552]), (0, [2022213768, 2005436552]), (1, []), (1, [2290574967])]

set_option maxRecDepth 100000 in
lemma tab4_ok : checkStage ([α0, α1, α2].map List.ofFn) ([α3, α3'].map List.ofFn) tab4 = true := by
  decide +kernel

lemma tab1_ok : checkStage (([] : List (Fin 8 → ℤ)).map List.ofFn) ([α0].map List.ofFn) tab1 = true := by
  decide +kernel

lemma tab2_ok : checkStage ([α0].map List.ofFn) ([α1].map List.ofFn) tab2 = true := by
  decide +kernel

lemma tab3_ok : checkStage ([α0, α1].map List.ofFn) ([α2].map List.ofFn) tab3 = true := by
  decide +kernel

/-! ### Commutation lemmas -/

/-- Orthogonality for `E8`. -/
def Orth (g h : Fin 8 → ℤ) : Prop := g ⬝ᵥ (E8 *ᵥ h) = 0

lemma isometry_bil (S : Matrix (Fin 8) (Fin 8) ℤ) (hS : Sᵀ * E8 * S = E8) (x y : Fin 8 → ℤ) :
    (S *ᵥ x) ⬝ᵥ (E8 *ᵥ (S *ᵥ y)) = x ⬝ᵥ (E8 *ᵥ y) := by
  rw [← bil_conj, hS]

lemma reflM_comm (g h : Fin 8 → ℤ) (hgh : Orth g h) : reflM g * reflM h = reflM h * reflM g := by
  have hhg : h ⬝ᵥ (E8 *ᵥ g) = 0 := by rw [bil_symm]; exact hgh
  apply mat_eq_of_mulVec
  intro x
  rw [← mulVec_mulVec, ← mulVec_mulVec, reflM_mulVec g, reflM_mulVec h x, reflM_mulVec h,
    reflM_mulVec g x]
  simp only [sub_dotProduct, smul_dotProduct, smul_eq_mul]
  rw [show h ⬝ᵥ (E8 *ᵥ g) = 0 from hhg, show g ⬝ᵥ (E8 *ᵥ h) = 0 from hgh]
  funext i
  simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul]
  ring

lemma reflM_wordInv_comm (g : Fin 8 → ℤ) :
    ∀ w : List (Fin 8 → ℤ), (∀ h ∈ w, Orth g h) → reflM g * wordInv w = wordInv w * reflM g
  | [], _ => by simp [wordInv]
  | h :: w, hw => by
    simp only [wordInv]
    rw [← Matrix.mul_assoc, reflM_wordInv_comm g w (fun h' hh' => hw h' (List.mem_cons_of_mem _ hh')),
      Matrix.mul_assoc, reflM_comm g h (hw h List.mem_cons_self), Matrix.mul_assoc]

lemma wordInv_fix : ∀ (w : List (Fin 8 → ℤ)) (x : Fin 8 → ℤ),
    (∀ g ∈ w, x ⬝ᵥ (E8 *ᵥ g) = 0) → wordInv w *ᵥ x = x
  | [], x, _ => by simp [wordInv]
  | g :: w, x, h => by
    simp only [wordInv]
    rw [← mulVec_mulVec, reflM_fix g x (h g List.mem_cons_self),
      wordInv_fix w x (fun g' hg' => h g' (List.mem_cons_of_mem _ hg'))]

lemma wordInv_sq : ∀ C : List (Fin 8 → ℤ), (∀ γ ∈ C, γ ⬝ᵥ (E8 *ᵥ γ) = 2) →
    C.Pairwise Orth → wordInv C * wordInv C = 1
  | [], _, _ => by simp [wordInv]
  | g :: w, hr, hp => by
    rw [List.pairwise_cons] at hp
    have ih := wordInv_sq w (fun γ hγ => hr γ (List.mem_cons_of_mem _ hγ)) hp.2
    simp only [wordInv]
    have hc := reflM_wordInv_comm g w hp.1
    calc wordInv w * reflM g * (wordInv w * reflM g) =
        wordInv w * (reflM g * wordInv w) * reflM g := by simp only [Matrix.mul_assoc]
      _ = wordInv w * (wordInv w * reflM g) * reflM g := by rw [hc]
      _ = (wordInv w * wordInv w) * (reflM g * reflM g) := by simp only [Matrix.mul_assoc]
      _ = 1 := by rw [ih, reflM_mul_self g (hr g List.mem_cons_self), Matrix.one_mul]

lemma wordInv_neg : ∀ C : List (Fin 8 → ℤ), (∀ γ ∈ C, γ ⬝ᵥ (E8 *ᵥ γ) = 2) →
    C.Pairwise Orth → ∀ γ ∈ C, wordInv C *ᵥ γ = -γ
  | [], _, _, γ, hγ => absurd hγ (List.not_mem_nil)
  | g :: w, hr, hp, γ, hγ => by
    rw [List.pairwise_cons] at hp
    simp only [wordInv]
    rw [← mulVec_mulVec]
    rcases List.mem_cons.1 hγ with rfl | hγw
    · rw [reflM_self γ (hr γ List.mem_cons_self), mulVec_neg,
        wordInv_fix w γ (fun g' hg' => hp.1 g' hg')]
    · have hγg : γ ⬝ᵥ (E8 *ᵥ g) = 0 := by rw [bil_symm]; exact hp.1 γ hγw
      rw [reflM_fix g γ hγg]
      exact wordInv_neg w (fun γ' hγ' => hr γ' (List.mem_cons_of_mem _ hγ')) hp.2 γ hγw

lemma wordInv_isometry : ∀ w : List (Fin 8 → ℤ), (∀ g ∈ w, g ⬝ᵥ (E8 *ᵥ g) = 2) →
    (wordInv w)ᵀ * E8 * wordInv w = E8
  | [], _ => by simp [wordInv]
  | g :: w, h => by
    have ih := wordInv_isometry w (fun g' hg' => h g' (List.mem_cons_of_mem _ hg'))
    simp only [wordInv]
    rw [transpose_mul]
    have : (reflM g)ᵀ * (wordInv w)ᵀ * E8 * (wordInv w * reflM g) =
        (reflM g)ᵀ * ((wordInv w)ᵀ * E8 * wordInv w) * reflM g := by
      simp only [Matrix.mul_assoc]
    rw [this, ih, reflM_isometry g (h g List.mem_cons_self)]

lemma comm_reflM_of_neg (S : Matrix (Fin 8) (Fin 8) ℤ) (hS : Sᵀ * E8 * S = E8) (γ : Fin 8 → ℤ)
    (hγ : S *ᵥ γ = -γ) : S * reflM γ = reflM γ * S := by
  apply mat_eq_of_mulVec
  intro x
  rw [← mulVec_mulVec, ← mulVec_mulVec, reflM_mulVec, reflM_mulVec, mulVec_sub, mulVec_smul, hγ]
  have : (S *ᵥ x) ⬝ᵥ (E8 *ᵥ γ) = -(x ⬝ᵥ (E8 *ᵥ γ)) := by
    have h := isometry_bil S hS x γ
    rw [hγ, mulVec_neg, dotProduct_neg] at h
    linarith
  rw [this]
  funext i
  simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul, Pi.neg_apply]
  ring

lemma comm_wordInv_of_neg (S : Matrix (Fin 8) (Fin 8) ℤ) (hS : Sᵀ * E8 * S = E8) :
    ∀ C : List (Fin 8 → ℤ), (∀ γ ∈ C, S *ᵥ γ = -γ) → S * wordInv C = wordInv C * S
  | [], _ => by simp [wordInv]
  | g :: w, h => by
    simp only [wordInv]
    rw [← Matrix.mul_assoc, comm_wordInv_of_neg S hS w (fun γ hγ => h γ (List.mem_cons_of_mem _ hγ)),
      Matrix.mul_assoc, comm_reflM_of_neg S hS g (h g List.mem_cons_self), Matrix.mul_assoc]

/-! ### The stages -/

/-- The six configurations. -/
def C0 : List (Fin 8 → ℤ) := []
def C1 : List (Fin 8 → ℤ) := [α0]
def C2 : List (Fin 8 → ℤ) := [α0, α1]
def C3 : List (Fin 8 → ℤ) := [α0, α1, α2]
def C4a : List (Fin 8 → ℤ) := [α0, α1, α2, α3]
def C4b : List (Fin 8 → ℤ) := [α0, α1, α2, α3']

def finals : List (List (Fin 8 → ℤ)) := [C0, C1, C2, C3, C4a, C4b]

/-- Every involution negating the roots of `C`, with small `(−1)`-eigenlattice, is conjugate to
`s_{C'}` for one of the six configurations `C'`. -/
def Stage (C : List (Fin 8 → ℤ)) : Prop :=
  ∀ S : Matrix (Fin 8) (Fin 8) ℤ, IsInvol S → NegRankLe S 4 → (∀ γ ∈ C, S *ᵥ γ = -γ) →
    ∃ C' ∈ finals, ConjE8 S (wordM C')

/-- The inductive step hypothesis: a further root in the `(−1)`-eigenlattice orthogonal to `C`. -/
def StepHyp (C : List (Fin 8 → ℤ)) : Prop :=
  ∀ S : Matrix (Fin 8) (Fin 8) ℤ, IsInvol S → NegRankLe S 4 → (∀ γ ∈ C, S *ᵥ γ = -γ) →
    ∀ δ : Fin 8 → ℤ, δ ⬝ᵥ (E8 *ᵥ δ) = 2 → (∀ γ ∈ C, δ ⬝ᵥ (E8 *ᵥ γ) = 0) → S *ᵥ δ = -δ →
      ∃ C' ∈ finals, ConjE8 S (wordM C')

theorem stage_of (C : List (Fin 8 → ℤ)) (hr : ∀ γ ∈ C, γ ⬝ᵥ (E8 *ᵥ γ) = 2)
    (hp : C.Pairwise Orth) (hfin : C ∈ finals) (hstep : StepHyp C) : Stage C := by
  intro S hS hk hC
  set W := wordInv C with hW
  have hWW : W * W = 1 := wordInv_sq C hr hp
  have hWiso : Wᵀ * E8 * W = E8 := wordInv_isometry C hr
  have hWC : ∀ γ ∈ C, W *ᵥ γ = -γ := wordInv_neg C hr hp
  have hcomm : S * W = W * S := comm_wordInv_of_neg S hS.1 C hC
  set T := S * W with hT
  by_cases hT1 : T = 1
  · have hSC : S = wordM C := by
      have h1 : wordInv C * wordM C = 1 := wordInv_mul C hr
      calc S = S * (W * wordM C) := by rw [hW, h1, Matrix.mul_one]
        _ = T * wordM C := by rw [hT, Matrix.mul_assoc]
        _ = wordM C := by rw [hT1, Matrix.one_mul]
    exact ⟨C, hfin, hSC ▸ ConjE8.refl _⟩
  · have hTiso : Tᵀ * E8 * T = E8 := by
      rw [hT, transpose_mul]
      calc Wᵀ * Sᵀ * E8 * (S * W) = Wᵀ * (Sᵀ * E8 * S) * W := by simp only [Matrix.mul_assoc]
        _ = E8 := by rw [hS.1, hWiso]
    have hTT : T * T = 1 := by
      calc T * T = S * (W * S) * W := by rw [hT]; simp only [Matrix.mul_assoc]
        _ = S * (S * W) * W := by rw [hT] at hcomm; rw [hcomm]
        _ = (S * S) * (W * W) := by simp only [Matrix.mul_assoc]
        _ = 1 := by rw [hS.2, hWW, Matrix.one_mul]
    have hTγ : ∀ γ ∈ C, T *ᵥ γ = γ := by
      intro γ hγ
      rw [hT, ← mulVec_mulVec, hWC γ hγ, mulVec_neg, hC γ hγ, neg_neg]
    have hperp : ∀ x, T *ᵥ x = -x → ∀ γ ∈ C, x ⬝ᵥ (E8 *ᵥ γ) = 0 := by
      intro x hx γ hγ
      have h := isometry_bil T hTiso x γ
      rw [hx, hTγ γ hγ, neg_dotProduct] at h
      linarith
    have hTS : ∀ x, T *ᵥ x = -x → S *ᵥ x = -x := by
      intro x hx
      have hWx : W *ᵥ x = x := wordInv_fix C x (hperp x hx)
      rw [← hx, hT, ← mulVec_mulVec, hWx]
    have hkT : NegRankLe T 4 := negRankLe_mono hk hTS
    obtain ⟨δ, hδ, hTδ⟩ := exists_neg_root T ⟨hTiso, hTT⟩ hT1 hkT
    exact hstep S hS hk hC δ hδ (hperp δ hTδ) (hTS δ hTδ)

theorem stepHyp_of_table (C ts : List (Fin 8 → ℤ)) (tab : List (ℕ × List ℕ))
    (h : checkStage (C.map List.ofFn) (ts.map List.ofFn) tab = true)
    (hnext : ∀ t ∈ ts, Stage (C ++ [t])) : StepHyp C := by
  intro S hS hk hC δ hδ hperp hSδ
  obtain ⟨t, ht, w, hw, hwt⟩ := checkStage_sound C ts tab h δ hδ hperp
  have hwr : ∀ g ∈ w, g ⬝ᵥ (E8 *ᵥ g) = 2 := fun g hg => (hw g hg).1
  set E := wordEquiv w hwr with hE
  have hS' : IsInvol (conjS E S) := hS.conj E
  have hk' : NegRankLe (conjS E S) 4 := hk.conj E
  have hfixC : ∀ γ ∈ C, wordM w *ᵥ γ = γ := by
    intro γ hγ
    apply wordM_fix
    intro g hg
    rw [bil_symm]
    exact (hw g hg).2 γ hγ
  have hinvC : ∀ γ ∈ C, wordInv w *ᵥ γ = γ := by
    intro γ hγ
    conv_lhs => rw [← hfixC γ hγ]
    rw [mulVec_mulVec, wordInv_mul w hwr, one_mulVec]
  have hconj : ∀ x, conjS E S *ᵥ x = wordInv w *ᵥ (S *ᵥ (wordM w *ᵥ x)) := by
    intro x
    simp only [conjS, hE, wordEquiv, mulVec_mulVec, Matrix.mul_assoc]
  have hneg : ∀ γ ∈ C ++ [t], conjS E S *ᵥ γ = -γ := by
    intro γ hγ
    rw [hconj]
    rcases List.mem_append.1 hγ with hγC | hγt
    · rw [hfixC γ hγC, hC γ hγC, mulVec_neg, hinvC γ hγC]
    · rw [List.mem_singleton.1 hγt, hwt, hSδ, mulVec_neg, ← hwt, mulVec_mulVec,
        wordInv_mul w hwr, one_mulVec]
  obtain ⟨C', hC', hconj'⟩ := hnext t ht (conjS E S) hS' hk' hneg
  exact ⟨C', hC', ConjE8.trans ⟨E, rfl⟩ hconj'⟩

/-- An injective family from mutually orthogonal roots. -/
theorem length_le_of_orth (S : Matrix (Fin 8) (Fin 8) ℤ) {k : ℕ} (hk : NegRankLe S k)
    (L : List (Fin 8 → ℤ)) (hr : ∀ γ ∈ L, γ ⬝ᵥ (E8 *ᵥ γ) = 2) (hp : L.Pairwise Orth)
    (hneg : ∀ γ ∈ L, S *ᵥ γ = -γ) : L.length ≤ k := by
  let V : Matrix (Fin 8) (Fin L.length) ℤ := Matrix.of fun i j => L[j] i
  have hVcol : ∀ y, V *ᵥ y = ∑ j, y j • L[j] := by
    intro y
    funext i
    simp only [V, mulVec, dotProduct, of_apply, Finset.sum_apply, Pi.smul_apply, smul_eq_mul]
    refine Finset.sum_congr rfl (fun j _ => ?_)
    ring
  have horth : ∀ j k : Fin L.length, j ≠ k → L[j] ⬝ᵥ (E8 *ᵥ L[k]) = 0 := by
    intro j k hjk
    rcases lt_or_gt_of_ne (Fin.val_ne_of_ne hjk) with h | h
    · exact List.pairwise_iff_getElem.1 hp j k j.2 k.2 h
    · rw [bil_symm]
      exact List.pairwise_iff_getElem.1 hp k j k.2 j.2 h
  have hinj : Function.Injective V.mulVec := by
    intro y y' hyy
    funext k
    have hk' : ∀ z, (V *ᵥ z) ⬝ᵥ (E8 *ᵥ L[k]) = 2 * z k := by
      intro z
      rw [hVcol, sum_dotProduct, Finset.sum_eq_single k]
      · have hkk : L[k] ⬝ᵥ (E8 *ᵥ L[k]) = 2 := hr _ (List.getElem_mem _)
        rw [smul_dotProduct, hkk, smul_eq_mul, mul_comm]
      · intro j _ hjk
        rw [smul_dotProduct, horth j k hjk, smul_zero]
      · intro h; exact absurd (Finset.mem_univ k) h
    have := hk' y
    rw [hyy, hk' y'] at this
    omega
  refine hk L.length V hinj ?_
  apply mat_eq_of_mulVec
  intro y
  rw [← mulVec_mulVec, hVcol, neg_mulVec, hVcol, mulVec_sum, ← Finset.sum_neg_distrib]
  refine Finset.sum_congr rfl (fun j _ => ?_)
  have hj : S *ᵥ L[j] = -L[j] := hneg _ (List.getElem_mem _)
  rw [mulVec_smul, hj, smul_neg]

theorem stepHyp_final (C : List (Fin 8 → ℤ)) (hr : ∀ γ ∈ C, γ ⬝ᵥ (E8 *ᵥ γ) = 2)
    (hp : C.Pairwise Orth) (hlen : C.length = 4) : StepHyp C := by
  intro S _ hk hC δ hδ hperp hSδ
  exfalso
  have h := length_le_of_orth S hk (C ++ [δ])
    (by
      intro γ hγ
      rcases List.mem_append.1 hγ with h | h
      · exact hr γ h
      · rw [List.mem_singleton.1 h]; exact hδ)
    (by
      rw [List.pairwise_append]
      refine ⟨hp, List.pairwise_singleton _ _, ?_⟩
      intro a ha b hb
      rw [List.mem_singleton.1 hb]
      show a ⬝ᵥ (E8 *ᵥ δ) = 0
      rw [bil_symm]
      exact hperp a ha)
    (by
      intro γ hγ
      rcases List.mem_append.1 hγ with h | h
      · exact hC γ h
      · rw [List.mem_singleton.1 h]; exact hSδ)
  rw [List.length_append, hlen] at h
  simp at h

/-! ### Concrete facts about the configurations -/

lemma C4a_roots : ∀ γ ∈ C4a, γ ⬝ᵥ (E8 *ᵥ γ) = 2 := by decide
lemma C4b_roots : ∀ γ ∈ C4b, γ ⬝ᵥ (E8 *ᵥ γ) = 2 := by decide
lemma C4a_orth : C4a.Pairwise Orth := by unfold Orth; decide
lemma C4b_orth : C4b.Pairwise Orth := by unfold Orth; decide

lemma sub_roots {C D : List (Fin 8 → ℤ)} (h : C ⊆ D) (hD : ∀ γ ∈ D, γ ⬝ᵥ (E8 *ᵥ γ) = 2) :
    ∀ γ ∈ C, γ ⬝ᵥ (E8 *ᵥ γ) = 2 := fun γ hγ => hD γ (h hγ)

theorem stage_C4a : Stage C4a :=
  stage_of C4a C4a_roots C4a_orth (by simp [finals]) (stepHyp_final C4a C4a_roots C4a_orth rfl)

theorem stage_C4b : Stage C4b :=
  stage_of C4b C4b_roots C4b_orth (by simp [finals]) (stepHyp_final C4b C4b_roots C4b_orth rfl)

theorem stage_C3 : Stage C3 := by
  have hr : ∀ γ ∈ C3, γ ⬝ᵥ (E8 *ᵥ γ) = 2 :=
    sub_roots (by intro γ hγ; simp only [C3, C4a, List.mem_cons] at hγ ⊢; tauto) C4a_roots
  have hp : C3.Pairwise Orth := List.Pairwise.sublist (by simp [C3, C4a]) C4a_orth
  refine stage_of C3 hr hp (by simp [finals]) (stepHyp_of_table C3 [α3, α3'] tab4 tab4_ok ?_)
  intro t ht
  rcases List.mem_cons.1 ht with rfl | ht
  · exact stage_C4a
  · rw [List.mem_singleton.1 ht]; exact stage_C4b

theorem stage_C2 : Stage C2 := by
  have hr : ∀ γ ∈ C2, γ ⬝ᵥ (E8 *ᵥ γ) = 2 :=
    sub_roots (by intro γ hγ; simp only [C2, C4a, List.mem_cons] at hγ ⊢; tauto) C4a_roots
  have hp : C2.Pairwise Orth := List.Pairwise.sublist (by simp [C2, C4a]) C4a_orth
  refine stage_of C2 hr hp (by simp [finals]) (stepHyp_of_table C2 [α2] tab3 tab3_ok ?_)
  intro t ht
  rw [List.mem_singleton.1 ht]
  exact stage_C3

theorem stage_C1 : Stage C1 := by
  have hr : ∀ γ ∈ C1, γ ⬝ᵥ (E8 *ᵥ γ) = 2 :=
    sub_roots (by intro γ hγ; simp only [C1, C4a, List.mem_cons] at hγ ⊢; tauto) C4a_roots
  have hp : C1.Pairwise Orth := List.pairwise_singleton _ _
  refine stage_of C1 hr hp (by simp [finals]) (stepHyp_of_table C1 [α1] tab2 tab2_ok ?_)
  intro t ht
  rw [List.mem_singleton.1 ht]
  exact stage_C2

theorem stage_C0 : Stage C0 := by
  refine stage_of C0 (by simp [C0]) List.Pairwise.nil (by simp [finals])
    (stepHyp_of_table C0 [α0] tab1 tab1_ok ?_)
  intro t ht
  rw [List.mem_singleton.1 ht]
  exact stage_C1

/-- **Classification of involutive isometries of `E8`**: every involutive isometry is
conjugate, by an integral isometry, to `s_C` or `−s_C` for one of the six configurations. -/
theorem classify_invol (S : Matrix (Fin 8) (Fin 8) ℤ) (hS : IsInvol S) :
    ∃ C ∈ finals, ConjE8 S (wordM C) ∨ ConjE8 S (-wordM C) := by
  rcases negRankLe_or S with hk | hk
  · obtain ⟨C, hC, h⟩ := stage_C0 S hS hk (by simp [C0])
    exact ⟨C, hC, Or.inl h⟩
  · obtain ⟨C, hC, h⟩ := stage_C0 (-S) hS.neg hk (by simp [C0])
    refine ⟨C, hC, Or.inr ?_⟩
    have := h.neg
    rwa [neg_neg] at this

end R13
end B905.LatticeL
