# Independent check of the claimed A13 counterexample, by counting homomorphisms.
# Z_g(D(G)) = |Hom(pi1(Sigma_g) x Z, G)| / |G|  (dimension of the Dijkgraaf-Witten space).
# G = { (g_1..g_n) in L^n : pi(g_i) all equal }, L = D_20 (order 40), pi(r)=1, pi(s)=0.
from fractions import Fraction
import itertools, numpy as np
M=20
els=[(k,f) for f in (0,1) for k in range(M)]          # r^k s^f
idx={e:i for i,e in enumerate(els)}; n=len(els)
def mul(a,b):
    k1,f1=a;k2,f2=b
    return ((k1+(-k2 if f1 else k2))%M,(f1+f2)%2)
T=np.array([[idx[mul(a,b)] for b in els] for a in els])
inv=np.array([next(j for j in range(n) if T[i,j]==idx[(0,0)]) for i in range(n)])
par=np.array([e[0]%2 for e in els])                    # pi(r^k s^f)=k mod 2
e0=idx[(0,0)]
def counts_genus(gen, subset_par_filter):
    # returns dict: parity vector -> number of homs  Gamma -> L with that parity vector
    pass
# genus 1: Gamma = Z^3 : commuting triples (a,b,c)
N1={}
for a in range(n):
    for b in range(n):
        if T[a,b]!=T[b,a]: continue
        for c in range(n):
            if T[a,c]==T[c,a] and T[b,c]==T[c,b]:
                key=(par[a],par[b],par[c]); N1[key]=N1.get(key,0)+1
# genus 2: Gamma = pi1(Sigma_2) x Z : (a1,b1,a2,b2,c), [a1,b1][a2,b2]=1, c central in image
def comm(a,b): return T[T[T[a,b],inv[a]],inv[b]]
N2={}
for c in range(n):
    K=[x for x in range(n) if T[x,c]==T[c,x]]
    # count pairs in K^2 by (commutator, parities)
    cnt={}
    for a in K:
        for b in K:
            key=(comm(a,b),par[a],par[b]); cnt[key]=cnt.get(key,0)+1
    for (x,pa,pb),v in cnt.items():
        for (y,pa2,pb2),w in cnt.items():
            if T[x,y]==e0:
                key=(pa,pb,pa2,pb2,par[c]); N2[key]=N2.get(key,0)+v*w
def Zg_G(Ncount, reps, order):
    return Fraction(sum(v**reps for v in Ncount.values()), order)
def restrict_even(Ncount):
    return {k:v for k,v in Ncount.items() if all(p==0 for p in k)}
import sys
R=int(sys.argv[1]) if len(sys.argv)>1 else 25
ordG=2*20**R; ordH=20
Z1C=Zg_G(N1,R,ordG); Z2C=Zg_G(N2,R,ordG)
# D(H^R): H = even-parity subgroup of order 20; Z_g(D(H)) from homs into H
Z1H=Fraction(sum(restrict_even(N1).values()),ordH); Z2H=Fraction(sum(restrict_even(N2).values()),ordH)
Z1D=Z1H**R; Z2D=Z2H**R
print("R",R,"Z1(D(H))",Z1H,"Z2(D(H))",Z2H)
for nm,v in [("Z1C",Z1C),("Z2C",Z2C),("Z1D",Z1D),("Z2D",Z2D)]: assert v.denominator==1, nm
d0=Z2C*Z1D-Z1C*Z2D
print("Delta_0 sign", (d0>0)-(d0<0), "log10|Delta0|", len(str(abs(d0.numerator))))
print("ratio Z2/Z1: C", float(Z2C/Z1C), " D", float(Z2D/Z1D))
