"""Exact fusion bases and lazy F/R coordinates for the rank-26 centre sector.

Coordinates use inclusion maps c -> a tensor b.  A complete set of such maps,
the simple-object half-braidings and the parent associator define every F/R
block; a dense global F table is neither required nor held in memory.
"""
import argparse
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import time

from rank26_centre_coordinates import (Probe, ROOT, CERT, read, LABELS, ZERO,
    ONE, Quadratic, decode, field_decode, encode, mul, power, mm,
    inverse_matrix, require, identity, clean, add)


class Object:
    def __init__(self,oid,labels,gamma):
        self.oid=oid;self.labels=[tuple(x) for x in labels];self.gamma=gamma
        self.by_parent={q:[k for z,k in self.labels if z==q] for q in LABELS}

    @lru_cache(None)
    def rows(self,x,q):
        return [(z,k,i) for z,k in self.labels for i in range(1,self.cat.n(z,x,q)+1)]

    @lru_cache(None)
    def cols(self,x,q):
        return [(z,k,i) for z,k in self.labels for i in range(1,self.cat.n(x,z,q)+1)]


class Fusion(Probe):
    def __init__(self,path):
        super().__init__();saved=read(path)
        require(saved['input_sha256']==self.hashes,'half-braiding inputs bind to parent certificate')
        Quadratic.delta=decode(saved['quadratic_splitting_discriminant'])
        self.source_sha256=hashlib.sha256(path.read_bytes()).hexdigest()
        self.objects={}
        for item in saved['objects']:
            gamma={(x['with'],x['outcome']):[[field_decode(v) for v in row] for row in x['matrix']]
                   for x in item['half_braiding']}
            obj=Object(item['centre_id'],item['restriction_copies'],gamma);obj.cat=self.cat
            self.objects[obj.oid]=obj
            for x in item['half_braiding']:
                key=x['with'],x['outcome']
                require(obj.rows(*key)==[tuple(v) for v in x['rows']] and
                        obj.cols(*key)==[tuple(v) for v in x['columns']],'half-braiding basis ordering')
        self.ids=self.fusion['bosonic_indices'];self.N=self.fusion['fusion_rules']
        require(set(self.objects)==set(self.ids),'complete rank-26 simple-object list')
        # X generates all six parent objects, so a morphism commuting with its
        # coherent half-braiding commutes with every parent's half-braiding.
        generated={'1','X'}
        while True:
            new=generated|{q for z in generated for q in LABELS if self.cat.n('X',z,q)}
            if new==generated:break
            generated=new
        require(generated==set(LABELS),'parent generator coverage')

    @lru_cache(None)
    def tensor_basis(self,a,b,q):
        aa,bb=self.objects[a],self.objects[b]
        return [(i,j,mu) for i,(x,_) in enumerate(aa.labels) for j,(y,_) in enumerate(bb.labels)
                for mu in range(1,self.cat.n(x,y,q)+1)]

    @lru_cache(None)
    def tensor_index(self,a,b,q):
        return {v:i for i,v in enumerate(self.tensor_basis(a,b,q))}

    def tensor_half_braiding(self,a,b,x):
        aa,bb=self.objects[a],self.objects[b]
        labels=[(q,k) for q in LABELS for k in range(len(self.tensor_basis(a,b,q)))]
        obj=Object((a,b),labels,{});obj.cat=self.cat
        def associator(position,q):
            left=[];right=[];blocks=[]
            for i,(pa,_) in enumerate(aa.labels):
                for j,(pb,_) in enumerate(bb.labels):
                    args=((pa,pb,x),(pa,x,pb),(x,pa,pb))[position]+(q,)
                    ll,rr,f=self.cat.block(*args)
                    blocks.append((len(left),len(right),f,self.inverse_F(*args) if f else []))
                    left.extend((i,j,e,mu,nu) for e,mu,nu in ll)
                    right.extend((i,j,e,mu,nu) for e,mu,nu in rr)
            f=[[ZERO for _ in right] for _ in left];fi=[[ZERO for _ in left] for _ in right]
            for l,r,ff,ii in blocks:
                for i,row in enumerate(ff):
                    for j,v in enumerate(row):f[l+i][r+j]=v
                for i,row in enumerate(ii):
                    for j,v in enumerate(row):fi[r+i][l+j]=v
            return left,right,f,fi
        def entry(o,q,out,nu,inp,mu):
            z,k=o.labels[out];w,l=o.labels[inp]
            return o.gamma[x,q][o.rows(x,q).index((z,k,nu))][o.cols(x,q).index((w,l,mu))]
        for q in LABELS:
            l1,r1,f1,fi1=associator(0,q)
            if not l1:continue
            l2,r2,f2,fi2=associator(1,q);l3,r3,f3,fi3=associator(2,q)
            ga=[[entry(aa,e,i,mu,k,alpha) if j==l and e==f and nu==beta else ZERO
                 for k,l,f,alpha,beta in l3] for i,j,e,mu,nu in l2]
            gb=[[entry(bb,e,j,mu,l,alpha) if i==k and e==f and nu==beta else ZERO
                 for k,l,f,alpha,beta in r2] for i,j,e,mu,nu in r1]
            matrix=mm(mm(mm(mm(f1,gb),fi2),ga),f3)
            ri={v:k for k,v in enumerate(obj.rows(x,q))};ci={v:k for k,v in enumerate(obj.cols(x,q))}
            out=[[ZERO for _ in ci] for _ in ri]
            reindex_r=[ri[e,self.tensor_index(a,b,e)[i,j,mu],nu] for i,j,e,mu,nu in l1]
            reindex_c=[ci[e,self.tensor_index(a,b,e)[i,j,mu],nu] for i,j,e,mu,nu in r3]
            for k,row in enumerate(matrix):
                for l,v in enumerate(row):
                    if v:out[reindex_r[k]][reindex_c[l]]=v
            obj.gamma[x,q]=out
        return obj

    def equations(self,p,c,x,variables):
        index={v:i for i,v in enumerate(variables)}
        for q in LABELS:
            if (x,q) not in p.gamma or (x,q) not in c.gamma:continue
            cr={v:i for i,v in enumerate(c.rows(x,q))};pc={v:i for i,v in enumerate(p.cols(x,q))}
            for i,(z,j,nu) in enumerate(p.rows(x,q)):
                for k,(w,l,mu) in enumerate(c.cols(x,q)):
                    row={}
                    for t in c.by_parent[z]:
                        value=c.gamma[x,q][cr[z,t,nu]][k]
                        if value:row[index[z,j,t]]=value
                    for t in p.by_parent[w]:
                        value=p.gamma[x,q][i][pc[w,t,mu]]
                        if value:
                            column=index[w,t,l];row[column]=row.get(column,ZERO)-value
                    if row:yield clean(row)

    def hom(self,p,c,expected,x='X'):
        variables=[(q,j,k) for q in LABELS for j in p.by_parent[q] for k in c.by_parent[q]]
        dimension=len(variables);target=dimension-expected;pivots={};processed=0
        require(target>=0,'expected fusion multiplicity exceeds ambient morphism dimension')
        if target:
            for row in self.equations(p,c,x,variables):
                processed+=1
                while row:
                    j=min(row)
                    if j not in pivots:
                        s=power(row[j],-1);pivots[j]={k:mul(v,s) for k,v in row.items()};break
                    row=add(row,pivots[j],-row[j])
                if len(pivots)==target:break
        require(len(pivots)==target,'intertwiner rank agrees with certified fusion coefficient')
        free=[j for j in range(dimension) if j not in pivots];vectors=[]
        for j in free:
            v={j:ONE}
            for k in sorted(pivots,reverse=True):
                value=-sum((mul(x,v.get(l,ZERO)) for l,x in pivots[k].items() if l!=k),ZERO)
                if value:v[k]=value
            vectors.append(v)
        # Full residual check includes rows not used in elimination.
        checked=0
        for row in self.equations(p,c,x,variables):
            for v in vectors:
                require(not sum((mul(co,v.get(j,ZERO)) for j,co in row.items()),ZERO),
                        'exact fusion-intertwiner residual')
            checked+=1
        return variables,vectors,{'variables':dimension,'elimination_rows':processed,
                                  'verified_rows':checked,'dimension':len(vectors),'generator':x}

    def pair(self,a,b):
        started=time.perf_counter();p=self.tensor_half_braiding(a,b,'X');spaces=[]
        print('tensor half-braiding',a,b,'seconds',time.perf_counter()-started,flush=True)
        for c in self.ids:
            n=self.N[a-1][b-1][c-1]
            if not n:continue
            variables,vectors,checks=self.hom(p,self.objects[c],n)
            spaces.append({'c':c,'variables':variables,'basis':[
                [[j,encode(v)] for j,v in sorted(row.items())] for row in vectors],'checks':checks})
        # Independent completeness check in every parent simple-object block.
        completeness=[]
        for q in LABELS:
            size=len(p.by_parent[q]);columns=[]
            for item in spaces:
                c=self.objects[item['c']]
                for encoded in item['basis']:
                    vec={j:field_decode(v) for j,v in encoded};vs=[tuple(x) for x in item['variables']]
                    for k in c.by_parent[q]:
                        columns.append([vec.get(vs.index((q,j,k)),ZERO) for j in range(size)])
            require(len(columns)==size,'fusion bases cover parent tensor-product restriction')
            if size:
                d=[list(row) for row in zip(*columns)];di=inverse_matrix(d)
                require(mm(di,d)==identity(size),'complete tensor decomposition')
            completeness.append({'parent':q,'dimension':size})
        return {'a':a,'b':b,'spaces':spaces,'completeness':completeness,
                'elapsed_seconds':time.perf_counter()-started}


def main():
    p=argparse.ArgumentParser();p.add_argument('--objects',type=int,nargs='+',required=True)
    p.add_argument('--right',type=int,nargs='+');p.add_argument('--output',type=Path,required=True)
    p.add_argument('--half-braidings',type=Path,default=ROOT/'source-data/rank26-centre-all26-20261108.json')
    a=p.parse_args();started=time.perf_counter();f=Fusion(a.half_braidings);pairs=[]
    for left in a.objects:
        for right in a.right or f.ids:
            result=f.pair(left,right);pairs.append(result)
            payload={'schema':'rprime4-centre-fusion-bases-v1',
                     'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                     'half_braidings_sha256':f.source_sha256,'input_sha256':f.hashes,
                     'pairs':pairs,'elapsed_seconds':time.perf_counter()-started}
            a.output.parent.mkdir(parents=True,exist_ok=True)
            a.output.write_text(json.dumps(payload,separators=(',',':'))+'\n')
            print('fusion bases verified',left,right,'spaces',len(result['spaces']),
                  'seconds',result['elapsed_seconds'],flush=True)


if __name__=='__main__':main()
