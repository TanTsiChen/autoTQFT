import budget
from r23_scalar import *
for x in [R(1,5),R(1,6),R(1,4),R(2,11),R(1,3)]:
 for d in (2,3):
    print('x,D',x,d)
    gs=R(1,40)
    a,b=(moments(k,x,gs,det=d) for k in ('W','G'))
    u,v=(moments(k,x,det=d) for k in ('W','G'))
    def ceiling(y):
        return (y*10000).__ceil__()
    print('upper ten-thousandths: tilted coefficients, untilted response, mass',
    [ceiling(t) for t in a+b], [ceiling(t) for t in u+v])
    A,B,C=[5*(i+j) for i,j in zip(a,b)]
    print('continuation',ceiling(A+B),ceiling(B+C),'minmax',ceiling(B*B-A*C),
        'bound',ceiling(B+(A+C)/2),'lambda',ceiling(5*sum((u[0],v[0]))),
        'vacancy cost',ceiling(8*u[1]+6*v[1]))
