# Re-derive DCW Lemma 6.1 (arXiv 2109.08787v1) irrational case for R(K(Rep S3), kappa):
# XX=1+X+Y, YY=1, XY=X, XZ=2Z, YZ=Z, ZZ=1+2X+Y+kappa Z.
import sympy as sp, itertools
kap=sp.symbols('kappa',positive=True)
s=sp.sqrt(24+kap**2); d=(kap+s)/2
# ring check (associativity) for a sample kappa
def ring(kv):
    B=['1','X','Y','Z']
    T={('1',b):{b:1} for b in B}
    for b in B: T[(b,'1')]={b:1}
    T[('X','X')]={'1':1,'X':1,'Y':1}; T[('Y','Y')]={'1':1}; T[('X','Y')]=T[('Y','X')]={'X':1}
    T[('X','Z')]=T[('Z','X')]={'Z':2}; T[('Y','Z')]=T[('Z','Y')]={'Z':1}
    T[('Z','Z')]={'1':1,'X':2,'Y':1,'Z':kv}
    def mul(u,v):
        out={}
        for a,ca in u.items():
            for b,cb in v.items():
                for c,cc in T[(a,b)].items(): out[c]=out.get(c,0)+ca*cb*cc
        return {c:v for c,v in out.items() if v}
    ok=all(mul(mul({a:1},{b:1}),{c:1})==mul({a:1},mul({b:1},{c:1})) for a in B for b in B for c in B)
    return ok
print('assoc ok kappa=18,24:',ring(18),ring(24))
fp=12+kap*d   # f_+ = FPdim(C)
f={'chi-':sp.expand(12+kap*(kap-s)/2),'3cyc':3,'transp':2}
print('f_+ f_- =',sp.simplify(fp*f['chi-']))
dimA=sp.radsimp(fp/f['chi-']); dimB=sp.expand(fp/3); dimE=sp.expand(fp/2)
print('dim A_chi- =',sp.simplify(dimA-(1+kap*d/6)))
# F(S)=1+aX+bY+cZ; FPdim equation; separate rational and sqrt parts
for name,dim in [('A',1+kap*d/6),('B',dimB),('E',dimE)]:
    a,b,c=sp.symbols('a b c')
    eq=sp.expand(1+2*a+b+c*d-dim)
    ssym=sp.Symbol('S'); eqS=sp.expand(eq.subs(s,ssym))
    print(name,': sqrt-coeff =',sp.factor(eqS.coeff(ssym,1)),'=0 ; rational part =',sp.factor(eqS.coeff(ssym,0)),'=0')
# DCW (6.5) as printed: (kappa-3b3)s = 2b1+6b2+3b3 kappa-18-kappa^2 ; correct is 12b1 (since 6*FPdim(X)=12)
# Solve the corrected irrational-case system for nonnegative integers
sols=[]
for a1,a2,b1,b2,c1,c2 in itertools.product(range(4),range(3),range(4),range(3),range(4),range(3)):
    if 2*a1+a2==0 and 2*b1+b2==3 and 2*c1+c2==5 and a1+b1+c1==3 and a2+b2+c2==2: sols.append((a1,a2,b1,b2,c1,c2))
print('corrected system solutions (a1,a2,b1,b2,c1,c2):',sols,' with a3=kappa/6,b3=kappa/3,c3=kappa/2, sum=kappa')
sols2=[]
for a1,a2,b1,b2,c1,c2 in itertools.product(range(4),range(3),range(4),range(3),range(4),range(3)):
    if 2*a1+a2==0 and b1+3*b2==9 and 2*c1+c2==5 and a1+b1+c1==3 and a2+b2+c2==2: sols2.append((a1,a2,b1,b2,c1,c2))
print('DCW-as-printed system solutions:',sols2)
