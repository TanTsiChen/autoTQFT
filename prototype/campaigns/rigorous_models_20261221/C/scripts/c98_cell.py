"""Generate the microscopic incidence and control tables of the one-cell rule."""
import budget
from itertools import product
from pathlib import Path
import json
central=[[i,j,i*j] for i,j in product([1,-1],repeat=2)]
def field(a,v):
    y=(a+1)%3
    return [central.index([(-u if l in (a,y) else u) for l,u in enumerate(v)]),v[y]]
def slot(k):return [k//3,1+k%3]
corners=['A1','A2','B1','B2']
words=[[s if i==j else -s for i in range(3)] for s in (1,-1) for j in range(3)]+[[1]*3,[-1]*3]
states=[dict(slot=slot(i),signal=v,rotation=words.index(v[-1:]+v[:-1]),
             flip=[words.index([-q if j==k else q for j,q in enumerate(v)]) for k in range(3)]) for i,v in enumerate(words)]
moves=['A12','B12','-','A01','B01','-','A1','A2','-','B1','B2','-']
pi={p:[0,1,2] for p in 'AB'};r=dict.fromkeys(corners,0)
rows=[]
for n,name in enumerate(moves):
    s=name[0]
    rows.append(dict(slot=slot(n),gate=name,through=list(zip(pi['A'],pi['B'])),
        contact={a:[pi[a[0]][(j-r[a])%3] for j in range(3)] for a in corners}))
    if len(name)==3:
        i,j=map(int,name[1:])
        pi[s]=[j if k==i else i if k==j else k for k in pi[s]]
    if name in r:r[name]+=1
print('final permutations',pi,r)
data=dict(corner=central,field=[[field(a,v) for v in central] for a in range(3)],
    clock=rows,port=states,transport='right j to left j+g',unit='J',penalty=20,
    arms=dict(A1=[1,0],A2=[0,1],B1=[-1,0],B2=[0,-1]))
Path('results/r7/c98_cell.json').write_text(json.dumps(data,indent=1)+'\n')
print('generated 4 triangle words, 8 port addresses, 12 clock positions')
