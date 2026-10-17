"""Exact high-power group families, including the specific A13 fiber product."""
import json,math,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]

def check(r,g,b,N,e):
    a=3*g*b*b-r; gap=a*a-5*g*g*b**4
    return {'B1001':a>0 and gap>=0,'B1001_squared_gap':gap,
            'B1006':N<=4*e*b*b,'B1006_gap':4*e*b*b-N}

def main():
    rows=[]
    # G_m={(g_i) in Dih(40)^m : rotation parities coincide}.
    for m in [1,2,3,10,24,25,26,50,100,1000]:
        r=(64**m+7*52**m)//2;g=2**(2*m+1);b=10**m
        rows.append(dict(family='A13_rotation_parity_fiber',m=m,group_order=2*20**m,
                         rank=r,invertibles=g,dmax=b,N=20,invertible_exponent=2,
                         **check(r,g,b,20,2)))
    # A=C_n^m, inversion by a single common C2 (a fiber product over C2).
    for n in range(3,101):
        for m in [1,2,3,10,25,100]:
            a=n**m;t=math.gcd(n,2)**m;r=(a*a+7*t*t)//2;g=2*t*t;b=a//t
            rows.append(dict(family='generalized_dihedral_common_complement',n=n,m=m,group_order=2*a,
                             rank=r,invertibles=g,dmax=b,N=math.lcm(n,2),invertible_exponent=2,
                             **check(r,g,b,math.lcm(n,2),2)))
    # Frobenius C_q^m : C_p, p|q-1. The complement is shared, not separately stacked.
    primes=[3,5,7,11,13,17,19,23,29,31,41,61,97]
    for q in primes:
        for p in [2,3,5,7,11,13]:
            if (q-1)%p:continue
            for m in [1,2,5,25,100]:
                a=q**m;r=p*p+(a*a-1)//p;g=p;b=a;N=p*q
                rows.append(dict(family='Frobenius_common_complement',q=q,p=p,m=m,group_order=p*a,
                                 rank=r,invertibles=g,dmax=b,N=N,invertible_exponent=p,
                                 **check(r,g,b,N,p)))
    assert all(x['B1001'] and x['B1006'] for x in rows)
    (ROOT/'results'/'fiber_gauntlet.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('exact fiber/Frobenius rows:',len(rows),'all pass')

if __name__=='__main__':
    import sys
    sys.set_int_max_str_digits(20000)
    main()
