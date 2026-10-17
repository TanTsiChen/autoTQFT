"""Primary-source twist controls; no reconstruction of exotic F-symbols."""
from pathlib import Path
from fractions import Fraction
import json
import sympy as sp
from exact_tests import cycle_decomposition, cyclo_sum

ROOT=Path(__file__).resolve().parents[1]
x=sp.Symbol('x')

def main():
    # Evans-Gannon (1006.1326), equation (2.5a).
    hg=[0]*39
    hg[0]=4;hg[13]=hg[26]=1
    for e in (6,11,2,5,7,8): hg[3*e]+=1
    ht=cyclo_sum(hg,1)
    ph=sp.Poly(sp.cyclotomic_poly(39,x),x)
    assert sp.Poly(ht**2-5*ht+3,x).rem(ph).is_zero
    assert sp.Poly(ht,x).degree()>0 and cycle_decomposition(hg) is None
    # Gannon-Morrison (1606.07165), equations (9), (13).
    eh=[0]*65;eh[0]=6
    for e in (1,2,3,4): eh[13*e]+=1
    gamma,delta,epsilon=(9,6,4,7),(3,2,10,11),(1,5,12,8)
    for e in gamma+delta+epsilon: eh[5*e]+=1
    cycles=cycle_decomposition(eh)
    assert {m:k for m,k in cycles.items() if k}=={1:4,5:1,13:1}
    # Compute sum S_0a^2 theta_a^n in Q(zeta_13); beta sum is rational.
    phi=sp.Poly(sp.cyclotomic_poly(13,x),x,domain=sp.QQ)
    def red(e): return sp.Poly(e,x,domain=sp.QQ).rem(phi).as_expr()
    z=x+x**12+x**5+x**8
    zp=x**2+x**11+x**3+x**10
    s0=(7-5*zp)/65
    sw1=(12+5*z+5*zp)/65
    sw2=(7-5*z)/65
    sg=(1+z+2*zp)/13
    sd=(1+2*z+zp)/13
    se=(-z+zp)/13
    weighted=[]
    for n in range(1,66):
        val=red(s0*s0+sw1*sw1+sw2*sw2+sp.Rational(3,25)
                +sp.Rational(4 if n%5==0 else -1,25)
                +sg*sg*sum(x**((e*n)%13) for e in gamma)
                +sd*sd*sum(x**((e*n)%13) for e in delta)
                +se*se*sum(x**((e*n)%13) for e in epsilon))
        assert val != 0
        weighted.append(val)
    assert weighted[64]==1
    for n in (13,26,39,52): assert weighted[n-1]==sp.Rational(4,5)
    for n in (5,10,15,20,25,30,35,40,45,50,55,60):
        j=next(j for j in range(1,66) if j%13==n%13 and j%5!=0)
        assert red(weighted[n-1]-weighted[j-1])==sp.Rational(1,5)
    # Positivity is exact from the center theorem for coprime n, the previous
    # 1/5 difference identity, and the exact rational values at multiples of 13.
    ah_exponents=sorted({3*i*i%17 for i in range(1,9)})
    assert len(ah_exponents)==8
    result={
      'Haagerup':{'source':'1006.1326, Eq. (2.5a)','rank':12,'twist_order':39,
                  'twist_multiplicities':hg,'trace1':'(5-sqrt(13))/2',
                  'trace_minimal_polynomial':'t^2-5t+3','permutation_spectrum':False},
      'extended_Haagerup':{'source':'1606.07165, Eqs. (9),(13)','rank':22,'twist_order':65,
                           'twist_multiplicities':eh,'permutation_cycles':cycles,
                           'all_higher_Gauss_sums_positive':True,
                           'exact_positivity_proof':'Let g_n=sum S_0a^2 theta_a^n. Coprime n are positive by the center higher-charge theorem. For 5|n,13 not|n, g_n=g_j+1/5 for a coprime j=n mod 13. For 13|n,5 not|n, g_n=4/5; g_65=1.',
                           'g_polynomials_in_zeta13':[str(v) for v in weighted],
                           'B913':'No conclusion about stoquastic realizability: both tested spectral necessary conditions pass.'},
      'Asaeda_Haagerup':{'source':'1501.07679, Example 5.5 and Figure 5',
                        'primitive_17_root_exponents_present':ah_exponents,
                        'primitive_17_root_exponents_absent':sorted(set(range(1,17))-set(ah_exponents)),
                        'permutation_spectrum':False,
                        'scope':'Only the primitive-17 part is used. The source table gives all other twists of orders dividing 8; no full S-matrix was reconstructed.'},
      'level_warning':'These are modular-data tests of cited, realized centers. They are not a construction of a stoquastic Hamiltonian, a VOA, or exotic F-symbols.'}
    (ROOT/'results/exotic_controls.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Haagerup, extended Haagerup, and Asaeda-Haagerup exact twist controls PASS')

if __name__=='__main__':main()
