import sympy as sp
n,m=sp.symbols('n m',positive=True)
d=(m+sp.sqrt(m**2+4*n))/2
s1=n+1+m*d-m**2-m; s2=2*n+1-m-(n/d)**2
print('NG identity:',sp.simplify(sp.radsimp(s1-s2)))
def ng(nn,mm):
    dd=(mm+sp.sqrt(mm**2+4*nn))/2
    return sp.nsimplify(sp.radsimp(sp.expand(2*nn+1+mm*dd-(nn+1)-mm**2-mm+0))) if False else sp.radsimp(sp.expand(2*nn+mm*dd-(nn+1)+2-mm**2-mm))
for (a,b,claim) in [(1,3,'(3sqrt13-11)/2'),(2,4,'4sqrt6-9'),(2,5,'(5sqrt33-29)/2'),(3,6,'12sqrt3-20'),(3,7,'(7sqrt61-55)/2'),(4,12,'24sqrt10-79'),(7,42,'336sqrt7-916'),(3,3,'(3sqrt21-7)/2'),(4,4,'8sqrt2-7'),(5,5,'(15sqrt5-23)/2'),(7,7,'(7sqrt77-47)/2'),(12,12,'48sqrt3-71'),(2,2,'2sqrt3-1'),(4,8,'16sqrt5-35'),(1,2,'2sqrt2-2'),(5,10,'?'),(7,14,'?')]:
    v=ng(a,b); print((a,b),v,claim,sp.N(v,8))
# Haagerup
dH=(3+sp.sqrt(13))/2; D=3+3*dH**2; print('H3 D',sp.radsimp(sp.expand(D)),'slack',sp.radsimp(sp.expand(D-6)))
# Rep(S3)-ext M=15,16
for M in [15,16]:
    k=6;rK=3;dd=(M+sp.sqrt(M*M+4*k))/2
    print('RepS3 ext',M,sp.radsimp(sp.expand(k-rK+dd**2-1+2-M*M-M)))
# m=2n monotone slack
vals=[sp.radsimp(sp.expand(1-(nn/(nn+sp.sqrt(nn*nn+nn)))**2)) for nn in range(1,9)]
print([sp.N(v,6) for v in vals])
print('21-12sqrt3=',sp.N(21-12*sp.sqrt(3)), ' (7/d)^2 for C7,14:',sp.N((7/(7+sp.sqrt(56)))**2))
