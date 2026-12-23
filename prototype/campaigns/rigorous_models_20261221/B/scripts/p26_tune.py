"""Exact parameter selection, model units J=1."""
from p26_probe import *
for case in [449,450,451]:
    x=R(1,5)
    S,l,r=W=atom(3,1,case==449,case==451,x)
    P,pl,pr=atom(3,1,case==449)
    print('B',case)
    for m in [R(1,40),R(1,16),R(1,12),R(1,10)]:
        w,g=[block(t,x,m) for t in (W,e(3))]
        a,b,c,d=5*w+4*g
        z=4*w+5*g
        print('m',m,'ratio per million',*[int(10**6*v) for v in [c,d,z[2],z[3]]])
    print('rho W,G',w[1],g[1])
    for i,j in [(5,4),(8,6),(11,8)]:
        print(i,j,'p per million floor',int(10**6/((1+w[1])**i*(1+g[1])**j)))
    c0=(P+a*eye(P.rows)).inv()[l,r]
    u=S.inv()*(eye(S.rows)[:,l]+eye(S.rows)[:,r])
    print('zW',a,'cW',c0,'upper hop',u[1]*u[5],int(10**6*u[1]*u[5]))
