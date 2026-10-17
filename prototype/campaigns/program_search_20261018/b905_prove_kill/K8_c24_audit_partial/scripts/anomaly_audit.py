"""Cyclic detection, affine twisted minima, and exact A7 Pin conjugation."""
from common import *
from itertools import combinations, product
from fractions import Fraction as F
from math import comb, factorial

def clifford_mul(a,b,n):
    # Euclidean e_i^2=-1. Bit words are ordered Clifford monomials.
    crossings=sum((b&((1<<i)-1)).bit_count() for i in range(n) if a>>i&1)
    sign=-1 if (crossings+(a&b).bit_count())%2 else 1
    return sign,a^b

def main():
    detection=[]
    for r in range(1,11):
        mon=[sum(1<<i for i in S) for k in [1,2,3] for S in combinations(range(r),k)]
        evaluations=[sum((x&m==m)<<x for x in range(1<<r)) for m in mon]
        assert len(basis(evaluations))==len(mon)==r+comb(r,2)+comb(r,3)
        detection.append({'rank':r,'cohomology_dimension':len(mon),'restriction_rank':len(mon)})
    # Odd Pin elements: select one positive and one negative vector.
    conjugations=0
    for t in range(1<<10):
        if t.bit_count()%2==0:continue
        i=next(i for i in range(10) if t>>i&1)
        j=next(i for i in range(10) if not(t>>i&1))
        y=(1<<i)|(1<<j)
        s1,w1=clifford_mul(y,t,10);s2,w2=clifford_mul(t,y,10)
        assert w1==w2 and s1==-s2
        conjugations+=1
    assert conjugations==512
    # D4 level 2 integrable weights; use orthogonal coordinates exactly.
    fundamental=[(F(1),F(0),F(0),F(0)),(F(1),F(1),F(0),F(0)),
                 (F(1,2),F(1,2),F(1,2),F(-1,2)),(F(1,2),)*4]
    rho=[3,2,1,0];d4=[]
    for a in product(range(3),repeat=4):
        if a[0]+2*a[1]+a[2]+a[3]>2:continue
        lam=[sum(a[j]*fundamental[j][i] for j in range(4)) for i in range(4)]
        minimum=sum(l*(l+2*p) for l,p in zip(lam,rho))/16-(lam[0]+lam[1])/2+F(1,2)
        assert minimum>=F(1,4)
        d4.append({'dynkin_labels':a,'minimum':str(minimum)})
    assert len(d4)==11
    b2=[]
    for lam in [(F(0),F(0)),(F(1),F(0)),(F(1,2),F(1,2))]:
        minimum=sum(l*(l+2*p) for l,p in zip(lam,[F(3,2),F(1,2)]))/8-lam[0]/2+F(1,8)
        b2.append(str(minimum));assert minimum>=F(1,8)
    # Hermite/Blichfeldt exclusion for Leech fixed ranks 1..7, exact pi lower bound.
    hermite=[]
    for s in range(1,8):
        # Compare Gamma(2+s/2)^2 < pi^s. Squaring avoids half-powers.
        if s%2==0:
            numerator=F(factorial(1+s//2)**2);exponent=s
        else:
            m=(s+3)//2
            gamma_coeff=F(factorial(2*m),4**m*factorial(m))
            numerator=gamma_coeff**2;exponent=s-1
        assert numerator<F(31,10)**exponent
        hermite.append({'rank':s,'gamma_squared_coefficient':str(numerator),'remaining_pi_power':exponent})
    save('anomaly_checks.json',{'cyclic_restriction_injectivity':detection,
          'odd_Pin_conjugations_in_dimension10':conjugations,'D4_level2_twisted_minima':d4,
          'B2_level1_twisted_minima':b2,'No25_twisted_lower_bound':1,
          'No25_orbifold_weight_one_dimension':24+3*40-96,'Leech_small_fixed_rank_exclusion':hermite})
    print('Anomaly: cyclic detection, 512 Pin identities, and all affine twisted minima verified.')

if __name__=='__main__':main()
