import os
p=os.path.expanduser('~/autoTQFT-data/work/multiplicity-budget/lean/MultiplicityBudget.lean')
s=open(p).read()
core=open(os.path.expanduser('~/autoTQFT-data/work/multiplicity-budget/lean/Core45.lean')).read()
body=core[core.index('theorem nearIntegral_indicator_core'):core.index('#print axioms')].rstrip()+'\n'
doc='''/-- **Algebraic core of Corollary 4.5** (rank-one extensions `R(K, κ)`). With `N = FPdim K`,
`d, d'` the roots of `x^2 = N + κ x`, and the indicator equations for the centre's
`K`-weight `a_Z = ∑_c d_c [F(Z):c]` and `ρ`-multiplicity `b_Z`, the Galois automorphism
exchanging `d, d'` forces `N ν = κ`, i.e. `ν₂(ρ) = κ / N`. The hypothesis
`A₂ + d B₂ = N + d^2` encodes `∑_{c ∈ K} d_c ν₂(c) = 1`. -/
'''
extra='''
/-- Corollary 4.5, algebraic form: with `ν = ±1` (self-dual `ρ`), `κ = N`. -/
theorem nearIntegral_kappa_eq_of_indicator {K : Type*} [Field K] [CharZero K] (σ : K ≃+* K)
    (N κ : ℕ) (d d' A₁ B₁ C₁ A₂ B₂ C₂ ν : K)
    (hd : σ d = d') (hd' : σ d' = d)
    (hsum : d + d' = κ) (hprod : d * d' = -N) (hne : d ≠ d')
    (hD0 : (N : K) + d ^ 2 ≠ 0) (hd0 : d ≠ 0)
    (hA : σ A₁ = A₂) (hB : σ B₁ = B₂) (hC : σ C₁ = C₂)
    (e1 : A₁ + d * B₁ = N + d ^ 2) (e2 : A₂ + d * B₂ = N + d ^ 2)
    (f1 : B₁ + d * C₁ = 0) (f2 : B₂ + d * C₂ = (N + d ^ 2) * ν)
    (hν : ν = 1 ∨ ν = -1) : κ = N := by
  have h := nearIntegral_indicator_core σ N κ d d' A₁ B₁ C₁ A₂ B₂ C₂ ν hd hd' hsum hprod hne
    hD0 hd0 hA hB hC e1 e2 f1 f2
  rcases hν with h1 | h1
  · rw [h1, mul_one] at h; exact_mod_cast h.symm
  · rw [h1] at h
    have : (κ : K) + N = 0 := by rw [← h]; ring
    have h0 : κ + N = 0 := by exact_mod_cast this
    have hN : N = 0 := by omega
    have hk : κ = 0 := by omega
    rw [hN, hk]
'''
anchor='\nend AutoTQFT'
i=s.rindex(anchor)
s=s[:i]+'\n'+doc+body+extra+s[i:]
a="   `nearGroup_indicator_core` and `nearGroup_k_eq_one_of_indicator`. The categorical and\n   number-theoretic inputs (indicator formula, Cauchy theorem, `σ₂(d) = d'`) are hypotheses."
b="   `nearGroup_indicator_core` and `nearGroup_k_eq_one_of_indicator`, and its generalization to\n   rank-one extensions (Corollary 4.5): `nearIntegral_indicator_core`,\n   `nearIntegral_kappa_eq_of_indicator`. The categorical and number-theoretic inputs\n   (indicator formula, Cauchy theorem, `σ₂(d) = d'`) are hypotheses."
assert s.count(a)==1
s=s.replace(a,b)
open(p,'w').write(s); print('ok')
