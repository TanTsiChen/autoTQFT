import mpmath as mp
mp.mp.dps=30
import importlib.util,sys
src=open('su3_verlinde.py').read().split('def report')[0]
exec(src)
for k in [6,7]:
    W,dims,N=su3(k); r=len(W)
    dual=[W.index((w[1],w[0])) for w in W]
    L=sum(N[(i,dual[i],c)] for i in range(r) for c in range(1,r))
    M=max(N.values())
    print(k,"sum_{c!=1} tr N_c =",L," M^2+M-2 =",M*M+M-2, " D-r=",mp.nstr(sum(x**2 for x in dims)-r,12))
    # S2 at (2,2)
    i=W.index((2,2)); MX=N[(i,dual[i],i)]; RX=dims[i]**2-MX*dims[i]
    print("  S2 at (2,2): M_X=",MX," FPdim R_X=",mp.nstr(RX,10), " M_X/2=",MX/2)
