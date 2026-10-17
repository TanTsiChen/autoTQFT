"""Fill exact Gauss phases and TY-center twists from published formulas."""
import cmath,json,math,pathlib
from fractions import Fraction as F
from flint import fmpq_poly as P
from wzw_corpus import Cyclo,enc
from mine import ball
ROOT=pathlib.Path(__file__).resolve().parents[1]

def phase(K,S,n):
    # Numerical identification is followed by two exact field checks and an
    # Arb-certified sign. No rounded complex number is accepted as evidence.
    value=sum(float(c)*cmath.exp(2j*math.pi*i/K.L) for i,c in enumerate(S.coeffs()))
    q=round(cmath.phase(value)*K.L/(2*math.pi))%K.L
    assert K.mul(S,S)==n*K.powers[(2*q)%K.L]
    positive=K.mul(S,K.powers[-q%K.L])
    conjugate=sum((c*K.powers[-i%K.L] for i,c in enumerate(positive.coeffs())),P([]))%K.mod
    assert conjugate==positive and ball(positive,K.L)>0
    return F(q,K.L)

def ty(n,sign):
    K=Cyclo(8*n); twists=[]; fs=[]
    for a in range(n):twists += [F(-a*a,n)%1]*2
    twists += [F(-a*b,n)%1 for a in range(n) for b in range(a+1,n)]
    for j in range(n):
        rho=[F(n*a-a*a+2*j*a,2*n)%1 for a in range(n)]
        S=sum((K.powers[int(-t*K.L)%K.L] for t in rho),P([]))
        t=(phase(K,S,n)+(F(1,2) if sign==-1 else 0))%1
        twists += [t/2,t/2+F(1,2)]
    N=math.lcm(*[t.denominator for t in twists])
    return N,twists

def main():
    path=ROOT/'results'/'families.jsonl';rows=[json.loads(x) for x in path.read_text().splitlines()]
    cache={}
    for r in rows:
        if r['family']=='pointed':
            twists=list(map(F,r['twists']));N=r['twist_order'];K=Cyclo(math.lcm(N,8));m=r['rank']
            S=sum((K.powers[int(t*K.L)] for t in twists),P([]));angle=phase(K,S,m)
            assert (angle*8).denominator==1
            r['central_charge_mod8']=str((angle*8)%8)
            r['linear_T_conductor']=math.lcm(*[(t-angle/3).denominator for t in twists])
            r['gauss_sums_1_to_6']={'L':K.L,'values':{str(p):enc(sum((K.powers[int(t*K.L*p)%K.L] for t in twists),P([]))) for p in range(1,7)}}
        if r['family']=='Tambara_Yamagami':
            n=r['rank']-1;sign=int(r['id'].split('sign')[1]);N,_=ty(n,sign);cache[n,sign]=N;r['fs_exponent']=N
        if r['family']=='TY_center' and r['id'].startswith('Center_TY_C'):
            n=int(r['id'].split('_C')[1]);N,ts=ty(n,1)
            r.update(fs_exponent=N,twist_order=N,linear_T_conductor=N,twists=list(map(str,ts)),
                     invertible_exponent=(n if n%2==0 else 2*n))
    path.write_text(''.join(json.dumps(x)+'\n' for x in rows))
    print('completed exact pointed Gauss sums and TY exponents',len(cache),flush=True)

if __name__=='__main__':main()
