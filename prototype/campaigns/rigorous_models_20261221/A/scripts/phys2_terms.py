"""One translation cell, one row per single-ion axis or axis pair."""
import measure
measure.begin()
import json
from pathlib import Path
P={'1':[[1,'XI']],'2':[[-1,'XZ']],'3':[[1,'ZX'],[-1,'IY']],'4':[[1,'ZY'],[-1,'IX']],
   'Q':[[-1,'ZZ']],'xt':[[1,'IX']],'zxt':[[1,'ZX']],'zt':[[1,'IZ']],
   'z':[[1,'ZI']],'flip':[[1,'XI'],[1,'XZ']],
   'x0':[[1,'XI']],'x1':[[1,'IX']],'z0':[[1,'ZI']],'z1':[[1,'IZ']]}
axes={a:dict(norm2=sum(c*c for c,p in w) if a!='flip' else 4,words=w) for a,w in P.items()}
rows=[]
def put(c,scale,*terms):
    assert len(terms) in (1,2)
    rows.append([c,scale,*terms])
def q(r,p,i=0,k=0):return ['q'+str(r),i,k,str(p)]
def e(axis,p,i=0,k=0):return [axis,i,k,p]
def f(r,a):return ['f'+str(r//2),0,0,a+str(r%2)]
boundary=[('h',0,0),('v',1,0),('h',0,1),('v',0,0)]
for r in range(4):
    put(-1,'D',f(r,'x'))
    for k,(j,x,y) in enumerate(boundary):
        put(1 if r==k else -1,'D',f(r,'z'),e(j,'z',x,y))
for a,i,k,j in [('h',1,0,1),('v',0,1,3)]:
    put(-1,'D',e(a,'zt'))
    put(-1,'t',e(a,'flip'),e(a,'flip',-i,-k))
    for r in range(2):
        for s in range(2):put(-1,'j',q(r,j),q(s,j+1,i,k))
        put(2*r-1,'t',q(r,j),e(a,'xt'))
        put(2*r-1,'t',q(r,j+1,i,k),e(a,'zxt'))
for p in range(1,5):put(-1,'j',q(0,p),q(1,p))
for r in range(2):put(2,'j',q(r,'Q'))
m=dict(card='A252',sites=['q0','q1','h','v','f0','f1'],d=4,
   units='D',scales={'D':[1,1],'t':[1,4],'j':[1,16]},
   encoding='rows [signed multiplier, scale, factors ...], factor [site,dx,dy,axis]. Axis = sum(words)/sqrt(norm2). Translate once per square.',
   axes=axes,rows=rows)
Path('results/phys2_pairs.json').write_text(json.dumps(m,indent=1)+'\n')
print('A252',len(rows),'axes or pairs,',sum(len(t)==4 for t in rows),'pair rows')
