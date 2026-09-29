import sympy as sp
m,n,k,s,T,d,M,kap,kk = sp.symbols('m n k s T d M kappa kk', real=True)
# TG identity
E = (d**2-1)+T
slack = E-(m-1)*(m+2)
sub = {s: d**2-1-m*d}
print("TG form1:", sp.simplify((slack-(s+T+m*(d-m)-(m-2))).subs(sub)))
print("TG form2:", sp.simplify((slack-(2*s+T+3-m-(d-m)**2)).subs(sub)))
# window polynomial
print(sp.expand((M**3-2*M**2-4*M+4).subs(M,3+sp.Symbol('t'))))
# squared form vs operator polynomial, m = k n
A = m**2+2*m-2*n-2
diff = sp.expand((A**2 - m**2*(m**2+4*n)).subs(m,k*n))
op = sp.expand(4*k**2*n**3*(k-2) - (8*k*n**2+8*k*n-4*n**2-8*n-4))
print("squared-form == operator poly:", sp.simplify(diff-op)==0)
# k=0: operator poly inequality 0 <= -4(n+1)^2 ; BI at m=0: 0 <= n+1
print("op poly at k=0:", sp.factor(op.subs(k,0)))
# enumerate small (k,n): does BI <=> operator poly?
bad=[]
for kv in range(0,6):
    for nv in range(1,30):
        mv=kv*nv
        dd=(mv+sp.sqrt(mv**2+4*nv))/2
        bi = sp.simplify(nv+mv*dd+1-(mv**2+mv))
        bi_ok = bool(bi>=0)
        opv = op.subs({k:kv,n:nv})
        op_ok = bool(opv<=0)
        if bi_ok!=op_ok: bad.append((kv,nv,bi_ok,op_ok))
print("BI vs operator-poly mismatches (k,n,BI,poly):", bad[:5], len(bad))
# R(Rep S3, M) slack at M=15,16
for Mv in (15,16):
    kap_v,k_v=6,3
    dv=(Mv+sp.sqrt(Mv**2+4*kap_v))/2
    f=(3*kap_v-k_v+1-Mv)-sp.Rational(kap_v**2)/dv**2
    print("R(RepS3,%d) slack"%Mv, sp.nsimplify(sp.radsimp(f)), bool(f>0))
# Z3+6
dv=3+2*sp.sqrt(3); print("Z3+6:", sp.radsimp(1-9/dv**2))
