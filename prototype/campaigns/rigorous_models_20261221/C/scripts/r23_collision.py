"""Analytic one- and two-site blocks and fourth order in x, no spectral numerics."""
import budget
from r23_scalar import *
from sympy import symbols, simplify, expand
from pathlib import Path
import json
from math import prod
from collections import Counter
# The drive axes commute on the four corners of one square.

out=Path('results/r23')
# The letters r and c are the active levels picked out of the physical doublets.
arms={'a':'Z0^a','e':'X1^-1','c':'Z2^-c','r':'X3^ab'}
def frame(s):
    return [int('a' in s),-int('e' in s),-int('c' in s),int('r' in s)+int('f' in s)]
for l,m,k in links('W'):
    f=[x-y for x,y in zip(frame(l),frame(m))]
    if k=='p':assert f==[1,1,-1,-1]
    elif k=='h':assert f==[0]*4
    else: assert sum(map(abs,f))==1
print('connected local graph',len(W),'states',Counter(k for _,_,k in links('W')))
record={'atoms':{'T':3,'S':4,'F':4,'A':4,'B':4,'C':3},
  'levels':{'A':'0+-e','B':'0+-f','C':'0+-','F':'0xyz'},
  'selectors':{'A':'a','B':'c','C':'ab'},
  'strong':[['ac0','ef0','A B (also for C occupied)'],['0f0','00r','B C (also for A occupied)']],
  'arms':arms,'vertex':[['x','0','L'],['y','0','N'],['z','x','H'],['z','y','K']],
  'weights':['2J','J','t'],'edges_W':links('W'),'edges_G':links('G'),
  'center_edges_per_cell':{'WW':2,'WG':4,'GG':2},'axis_order':['Z','X','Z','X']}
(out/'cell.json').write_text(json.dumps(record,indent=2)+'\n')
# Trim to second excitation, which includes all paths through degree four.
def height(k,w):
    return (len(w)-w.count('0')) if k=='W' else {'0':0,'x':1,'y':1,'z':2}[w]
def response(k):
    words=W if k=='W' else G
    words=sorted(words,key=lambda i:height(k,i))
    n=sum(height(k,i)==1 for i in words)
    l=sum(height(k,i)==2 for i in words)
    t,w=symbols('t w',nonzero=True)
    # Empty word, singles, doubles and triples are grouped by height.
    H=Matrix.diag(*[2*(len(i)-i.count('0')) for i in words])
    for a,b,j in links(k):
        i,r=words.index(a),words.index(b)
        c={'p':1,'h':1,'w':t,'v':t}[j]
        phase=w if j=='p' or (a,b)==('y','z') else R(1)
        H[r,i]=-c*phase
        H[i,r]=-c/phase
    X=slice(1,n+1)
    Y=slice(n+1,n+1+l)
    M=H[X,X]; D=H[Y,Y]
    u=-H[X,0]/t
    print(k,words,'n1,n2',n,l)
    v=M.inv()*u
    alpha=(u.T*v)[0]
    beta=(v.T*v)[0]
    y=-H[Y,X]*v/t
    yt=-v.T*H[X,Y]/t
    cost=expand((yt*D.inv()*y)[0])
    c=expand(alpha*beta-cost)
    amp=-c.coeff(w,1)
    assert amp>0 and amp==-c.coeff(w,-1)
    opt=c.subs(w,1)
    assert expand(c-opt-amp*(2-w-1/w))==0
    print('alpha beta v y T optimum and gain per directed loop',alpha,beta,list(v),list(y),cost,opt,amp)
    return alpha,beta,opt,amp
aw,bw,ow,jw=response('W')
ag,bg,og,jg=response('G')
assert (aw,bw,jw)==(R(13,6),R(47,36),R(5,112))
assert (ag,bg,og,jg)==(1,R(1,2),0,R(1,8))
print('cost of wrong Q or G',3*jw,4*jg)
print('blocked pair folds WW WG GG',2*aw*bw,aw*bg+ag*bw,2*ag*bg)
bulk=ow+og+2*(2*aw*bw)+4*(aw*bg+ag*bw)+2*(2*ag*bg)
print('per cell, common bulk H2 H4',-aw-ag,bulk)
print('without GG',bulk-4*ag*bg)
(out/'response.json').write_text(json.dumps({'W':list(map(str,(aw,bw,ow,jw))),
    'G':list(map(str,(ag,bg,og,jg))),'H2':str(-aw-ag),'H4':str(bulk)},indent=2)+'\n')
# Count physical directed level processes before resolving each trit or sign matrix.
print('detunings 4, one-way collision 4, relay 2, trit 7, vertex 4')
print('inter-center blocker bonds',2*9+4*3+2,'selector bonds',3)
# A real test for C356 on an allowed set of signs: all trits even and each
# four-leg product positive can be realized by repeating an even word on all vertices.
for x in product((1,-1),repeat=4):
    charge=prod(x)
    if x in [(1,)*4,(1,1,-1,-1)]:
        print('C356 equal-charge numerator',x,charge,(x[0]*charge+sum(x[1:]))**2)
print('C359 inverse',Matrix([[2,-1],[-1,2]]).inv())
# Rank of the six-variable projector in the axis basis, contrast on a five-
# site marginal and in full support (balanced Fourier probes).
def mult(v):return [0,1,-1][v]
def cos(v):return [2,-1,-1][v]
def hits(mask):
    return sum((a*i+j-c*k-a*b*l)%3==0 and
                 prod((mult,cos)[int(m)](v) for m,v in zip(mask[:4],(i,j,k,l)))*
                 [1,a,b,a*b][mask[4]]*[1,c][mask[5]]
               for i,j,k,l in product(range(3),repeat=4) for a,b,c in product([1,-1],repeat=3))
for weight in [5,6]:
    pick=next((mask,hits(mask)) for mask in product(range(2),range(2),range(2),range(2),range(4),[1])
              if (mask[4]!=0)==(weight==6) and hits(mask))
    print('degree',weight,pick)
# Arbitrary strength k on the collision, including k=0.
k=symbols('k')
w=symbols('w', nonzero=True)
chain=Matrix([[4,-k/w,0],[-k*w,4,-1],[0,-1,4]])
h=Matrix([1,R(1,3),R(7,6)])
off=(h.T*chain.inv()*h)[0]
rest=(Matrix([R(1,3),R(7,6)]).T*Matrix([[4,-1],[-1,4]]).inv()*Matrix([R(1,3),R(7,6)]))[0]+(1+R(49,36)+R(1,9))/4
const=simplify(aw*bw-(off+rest).subs(w,1))
assert const.subs(k,1)==ow
assert simplify(aw*bw-off-rest-const-5*k*(2-w-1/w)/(8*(15-k**2)))==0
print('common square scalar as a function of k',const)
assert simplify(5*k/(8*(15-k**2))).subs(k,1)==jw
