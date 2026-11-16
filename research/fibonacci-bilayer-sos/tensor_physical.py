"""Matrix-free global Rayleigh trial preparation and tensor contractions at total M=0.

The physical calculation supplies a parent for testing local representability.
No stored ED vectors, energies or momentum labels enter this module.
"""
import json
import numpy as np
from scipy.sparse import csr_matrix
from bilayer import cluster,matrix,physical


class Layer:
    def __init__(self, dimension):
        self.d=dimension;l=int(dimension==2)
        h={k:v for k,v in physical().items() if all(i%2==l for i in k)}
        dims,h,_=cluster(range(l,18,2),h,False)
        self.level={}
        for m in range(-9,10,2):
            act=matrix(dims,h,m)
            codes=act.states
            digits=np.array(np.unravel_index(codes,dims)).T
            self.level[m]=dict(codes=codes,digits=digits,H=act.numeric(),norm=act.norm,
                               sz=(dimension-1)/2-digits)
        self.plus={}
        for m in range(-9,9,2):
            curr=self.level[m];higher=self.level[m+2]['codes'];out=[]
            for i in range(9):
                b=curr['digits'][:,i];ok=np.flatnonzero(b>0)
                dest=curr['codes'][ok]-dimension**(8-i)
                row=np.searchsorted(higher,dest)
                if not np.array_equal(higher[row],dest):raise ValueError('ladder map')
                out.append(csr_matrix((np.sqrt(b[ok]*(dimension-b[ok])),(row,ok)),
                                       shape=(len(higher),len(b))))
            self.plus[m]=out


class Bilayer:
    def __init__(self):
        self.a=Layer(4);self.b=Layer(2);self.ix={};offset=0
        for m,ac in self.a.level.items():
            dims=(len(ac['codes']),len(self.b.level[-m]['codes']))
            self.ix[m]=(slice(offset,offset+np.prod(dims)),dims);offset+=np.prod(dims)
        self.size=int(offset)
        c=np.zeros((9,9))
        for k,v in physical().items():
            if len(k)==2 and k[0]%2!=k[1]%2:
                i,j=sorted(k,key=lambda u:u%2);c[i//2,j//2]=float(v)
        self.cross=c
        self.build_cross(c)

    def build_cross(self,c):
        self.zz={};self.flip={}
        for m in self.ix:
            self.zz[m]=self.a.level[m]['sz'] @ c @ self.b.level[-m]['sz'].T
            if m==9:continue
            self.flip[m]=[sum(z*p for z,p in zip(line,self.b.plus[-m-2]) if z).toarray()/2
                          if np.any(line) else None for line in c]

    def unpack(self,x):
        return {m:x[sl].reshape(dims) for m,(sl,dims) in self.ix.items()}

    def action(self,x):
        blocks=self.unpack(x);y=np.empty_like(x);out=self.unpack(y)
        for m,v in blocks.items():
            out[m][:]=self.a.level[m]['H'] @ v+(self.b.level[-m]['H'] @ v.T).T+self.zz[m]*v
        for m in range(-9,9,2):
            v=blocks[m];w=blocks[m+2]
            for p,q in zip(self.a.plus[m],self.flip[m]):
                if q is None:continue
                out[m+2]+=p @ (v @ q)
                out[m]+=(p.T @ w) @ q.T
        return y

    def parent(self,folder):
        from collections import defaultdict
        meta=json.loads((folder/'parent.json').read_bytes());sides=[]
        for side,blocks in zip((self.a,self.b),meta['layers']):
            mats=defaultdict(list);pos=0
            for entry in blocks:
                with np.load(folder/entry['file']) as v:q=v['co'];m=int(v['twice_m'])
                w=(q[:,:,0]+1j*q[:,:,1])*np.sqrt(side.level[m]['norm'][:,None])
                ids=np.arange(pos,pos+w.shape[1]);pos+=w.shape[1];mats[m].append((ids,w))
            sides.append(mats)
        with np.load(folder/'coefficients.npz') as v:q=v['co']
        coeff=q[:,:,0]+1j*q[:,:,1];vec=np.zeros(self.size,complex)
        for m,v in self.unpack(vec).items():
            for i,a in sides[0].get(m,()):
                for j,b in sides[1].get(-m,()):v+=a @ coeff[np.ix_(i,j)] @ b.T
        return vec/np.linalg.norm(vec)
