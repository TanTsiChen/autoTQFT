"""Construct centre intertwiners by spherical averaging, then verify exactly.

Every accepted vector is checked against the generating half-braiding.  The
tensor-product decomposition is also checked for completeness; the averaging
formula is a construction method, not a substitute for those checks.
"""
import argparse
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import time

from rank26_fusion_coordinates import Fusion, ROOT, LABELS, ZERO, ONE, mul, power, inverse_matrix, require, encode
from rank26_centre_coordinates import Span


class AverageFusion(Fusion):
    @lru_cache(None)
    def weights(self,i,z):
        dual=self.cat.dual[i];left,right,f=self.cat.block(z,i,dual,z)
        inv=self.inverse_F(z,i,dual,z);unit=right.index(('1',1,1));result=[]
        scale=mul(mul(self.dims[i],self.dims[i]),power(self.G,-1))
        for e in LABELS:
            for beta,mu in itertools.product(range(1,self.cat.n(z,i,e)+1),repeat=2):
                value=sum((mul(inv[unit][left.index((e,beta,nu))],f[left.index((e,mu,nu))][unit])
                           for nu in range(1,self.cat.n(e,dual,z)+1)),ZERO)
                if value:result.append((e,beta,mu,mul(scale,value)))
        return result

    @lru_cache(None)
    def average_terms(self,c,q,k):
        c=self.objects[c];terms=[]
        for i in LABELS:
            for z in LABELS:
                for e,beta,mu,weight in self.weights(i,z):
                    if (i,e) not in c.gamma:continue
                    inverse=self.gamma_inverse(c.oid,i,e)
                    for s in c.by_parent[z]:
                        column=c.rows(i,e).index((z,s,mu))
                        for lam in range(1,self.cat.n(i,q,e)+1):
                            row=c.cols(i,e).index((q,k,lam))
                            value=inverse[row][column]
                            if value:terms.append((i,e,z,s,beta,lam,mul(weight,value)))
        return terms

    @lru_cache(None)
    def gamma_inverse(self,c,i,e):return inverse_matrix(self.objects[c].gamma[i,e])

    def tensor_half_braiding(self,a,b,x):
        p=super().tensor_half_braiding(a,b,x)
        for i in LABELS:
            if i!=x:p.gamma.update(super().tensor_half_braiding(a,b,i).gamma)
        return p

    def hom(self,p,c,expected,x='X'):
        started=time.perf_counter()
        variables=[(q,j,k) for q in LABELS for j in p.by_parent[q] for k in c.by_parent[q]]
        index={v:j for j,v in enumerate(variables)}
        rows={key:{v:j for j,v in enumerate(p.rows(*key))} for key in p.gamma}
        cols={key:{v:j for j,v in enumerate(p.cols(*key))} for key in p.gamma}
        span=Span();vectors=[];attempted=0
        for q,j,k in variables:
            attempted+=1;vector={}
            for i,e,z,s,beta,lam,value in self.average_terms(c.oid,q,k):
                column=cols[i,e][q,j,lam]
                for r in p.by_parent[z]:
                    v=p.gamma[i,e][rows[i,e][z,r,beta]][column]
                    if v:
                        out=index[z,r,s];vector[out]=vector.get(out,ZERO)+mul(value,v)
            vector={j:v for j,v in vector.items() if v}
            if span.append(vector):vectors.append(span.rows[-1][1])
            if len(vectors)==expected:break
        require(len(vectors)==expected,'averaged maps span the expected fusion space')
        checked=0
        for row in self.equations(p,c,x,variables):
            for v in vectors:
                require(not sum((mul(co,v.get(j,ZERO)) for j,co in row.items()),ZERO),
                        'averaged inclusion commutes with the generating half-braiding')
            checked+=1
        print('averaged space',p.oid,c.oid,'dimension',expected,'attempts',attempted,
              'seconds',time.perf_counter()-started,flush=True)
        return variables,vectors,{'variables':len(variables),'averaged_columns':attempted,
                                  'verified_rows':checked,'dimension':len(vectors),'generator':x,
                                  'construction':'spherical averaging'}


class HybridFusion(AverageFusion):
    """Use elimination for small spaces and averaging for large spaces."""
    def pair(self,a,b):
        sizes={q:len(self.tensor_basis(a,b,q)) for q in LABELS}
        width=max(sum(sizes[q]*len(self.objects[c].by_parent[q]) for q in LABELS)
                  for c in self.ids if self.N[a-1][b-1][c-1])
        self.use_average=width>60
        return Fusion.pair(self,a,b)

    def tensor_half_braiding(self,a,b,x):
        return (AverageFusion.tensor_half_braiding(self,a,b,x) if self.use_average
                else Fusion.tensor_half_braiding(self,a,b,x))

    def hom(self,p,c,expected,x='X'):
        width=sum(len(p.by_parent[q])*len(c.by_parent[q]) for q in LABELS)
        return (AverageFusion.hom(self,p,c,expected,x) if self.use_average and width>30
                else Fusion.hom(self,p,c,expected,x))


def main():
    p=argparse.ArgumentParser();p.add_argument('--objects',type=int,nargs='+',required=True)
    p.add_argument('--right',type=int,nargs='+',required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();started=time.perf_counter();f=AverageFusion(ROOT/'source-data/rank26-centre-all26-20261108.json')
    pairs=[]
    for x in a.objects:
        for y in a.right:pairs.append(f.pair(x,y))
    result={'schema':'rprime4-centre-fusion-bases-v1','script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'half_braidings_sha256':f.source_sha256,'input_sha256':f.hashes,'pairs':pairs,
            'elapsed_seconds':time.perf_counter()-started}
    a.output.write_text(json.dumps(result,separators=(',',':'))+'\n')
    print('averaging construction and exact verification passed',flush=True)


if __name__=='__main__':main()
