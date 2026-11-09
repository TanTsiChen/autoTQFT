"""Exact centre coordinates, recovered from certified tube matrix units.

The parent associator and central idempotents are certificate inputs.  Centre
object IDs retain the numbering in that certificate.  Fusion-space bases need
not be orthonormal; no floating-point quantity is used for acceptance.
"""
import argparse
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import sys
import time

from rank26_braiding_probe import (Probe, read, CERT, ROOT, Category, LABELS,
                                 ZERO, ONE, W, decode, encode, mul, power,
                                 inverse_matrix, require, mm, identity)
from centre import Tube

kmul,kpower,kencode=mul,power,encode


class Quadratic:
    """The certified splitting field K[v]/(v^2-Delta), without approximation."""
    delta=None
    def __init__(self,a=ZERO,b=ZERO):self.a,self.b=a,b
    def __bool__(self):return bool(self.a or self.b)
    def __eq__(self,other):
        if isinstance(other,Quadratic):return self.a==other.a and self.b==other.b
        return not self.b and self.a==other
    def __neg__(self):return Quadratic(-self.a,-self.b)
    def __add__(self,other):
        if isinstance(other,Quadratic):return Quadratic(self.a+other.a,self.b+other.b)
        return Quadratic(self.a+other,self.b)
    __radd__=__add__
    def __sub__(self,other):return self+-other
    def __rsub__(self,other):return -self+other
    def __mul__(self,other):
        if isinstance(other,Quadratic):
            return Quadratic(kmul(self.a,other.a)+kmul(self.delta,kmul(self.b,other.b)),
                             kmul(self.a,other.b)+kmul(self.b,other.a))
        return Quadratic(kmul(self.a,other),kmul(self.b,other))
    __rmul__=__mul__


def mul(a,b):
    if isinstance(a,Quadratic):return a*b
    if isinstance(b,Quadratic):return b*a
    return kmul(a,b)


def power(a,n):
    if not isinstance(a,Quadratic):return kpower(a,n)
    if n<0:
        inv=kpower(kmul(a.a,a.a)-kmul(a.delta,kmul(a.b,a.b)),-1)
        return power(Quadratic(kmul(a.a,inv),-kmul(a.b,inv)),-n)
    result=ONE
    while n:
        if n%2:result=mul(result,a)
        a=mul(a,a);n//=2
    return result


def encode(x):
    return [kencode(x.a),kencode(x.b)] if isinstance(x,Quadratic) else [kencode(x),kencode(ZERO)]


def field_decode(x):
    a,b=map(decode,x)
    return Quadratic(a,b) if b else a


def mm(a,b):
    require(bool(a) and bool(b) and len(a[0])==len(b),'matrix dimensions')
    out=[[ZERO for _ in b[0]] for _ in a]
    support=[[(j,y) for j,y in enumerate(row) if y] for row in b]
    for i,row in enumerate(a):
        for k,x in enumerate(row):
            if x:
                for j,y in support[k]:out[i][j]+=mul(x,y)
    return out


def inverse_matrix(a):
    n=len(a);m=[row.copy()+[ONE if i==j else ZERO for j in range(n)] for i,row in enumerate(a)]
    for j in range(n):
        p=next((i for i in range(j,n) if m[i][j]),None)
        require(p is not None,'singular coordinate matrix')
        m[p],m[j]=m[j],m[p];s=power(m[j][j],-1)
        m[j]=[mul(x,s) for x in m[j]]
        for i in range(n):
            if i!=j and m[i][j]:
                s=m[i][j];m[i]=[x-mul(s,y) for x,y in zip(m[i],m[j])]
    return [row[n:] for row in m]


def clean(v):
    return {i:x for i,x in v.items() if x}


def add(v,w,s=ONE):
    out=v.copy()
    for i,x in w.items():
        out[i]=out.get(i,ZERO)+mul(s,x)
    return clean(out)


class Span:
    """Incremental exact echelon basis of sparse coordinate columns."""
    def __init__(self):
        self.rows=[]

    def append(self,v):
        v=v.copy()
        for p,w in self.rows:
            if p in v:
                v=add(v,w,-v[p])
        if not v:
            return False
        p=min(v); inverse=power(v[p],-1)
        self.rows.append((p,{j:mul(x,inverse) for j,x in v.items()}))
        return True


class Coordinates(Probe):
    def __init__(self):
        super().__init__()
        Quadratic.delta=decode(self.split['quadratic_splitting_discriminant'])
        self.tube=Tube(read(CERT/'ufc/category.spec.json.xz'))
        self.products={}

    def bp(self,i,j):
        key=(i,j)
        if key not in self.products:
            self.products[key]=self.tube.multiply(self.tube.basis[i],self.tube.basis[j])
        return self.products[key]

    def product(self,v,w):
        out={}
        for i,x in v.items():
            for j,y in w.items():
                if self.tube.basis[j][1]!=self.tube.basis[i][0]:
                    continue
                coefficient=mul(x,y)
                for k,z in self.bp(i,j).items():
                    out[k]=out.get(k,ZERO)+mul(coefficient,z)
        return clean(out)

    def idempotent(self,oid):
        column=[row[oid-1] for row in self.split['primitive_idempotents_in_kernel_coordinates']]
        values=mm(self.K,[[field_decode(x)] for x in column])
        return {self.tube.index[tuple(b)]:v[0] for b,v in
                zip(self.kernel['diagonal_tube_basis'],values) if v[0]}

    def matrix_units(self,oid):
        obj=self.spectrum['objects'][oid-1]; restriction=obj['restriction']
        z=next(i+1 for i,n in enumerate(restriction) if n==1)
        e=self.idempotent(oid)
        p={i:v for i,v in e.items() if self.tube.basis[i][0]==z}
        require(p,'minimal corner is nonzero')
        pivot=min(p)
        pp=power(p[pivot],-1)
        vectors=[]; labels=[]; duals={}
        for t,n in enumerate(restriction,1):
            if not n: continue
            span=Span(); group=[]
            candidates=[self.tube.index[z,z,1,z,1,1]] if t==z else []
            candidates += [i for i,b in enumerate(self.tube.basis) if b[:2]==(z,t) and i not in candidates]
            for i in candidates:
                v=self.product({i:ONE},p)
                if span.append(v):
                    group.append(len(vectors));vectors.append(v);labels.append((LABELS[t-1],len(group)-1))
                if len(group)==n:break
            require(len(group)==n,'left ideal has expected restriction')
            pairing=[]; generators=[]; span=Span()
            for u,b in enumerate(self.tube.basis):
                if b[:2]!=(t,z): continue
                row=[]
                for r in group:
                    uv=self.product({u:ONE},vectors[r])
                    c=mul(uv.get(pivot,ZERO),pp)
                    require(uv==clean({k:mul(c,x) for k,x in p.items()}),'minimal-corner scalar pairing')
                    row.append(c)
                if span.append({j:v for j,v in enumerate(row) if v}):
                    pairing.append(row);generators.append(u)
                if len(pairing)==n:break
            require(len(pairing)==n,'nondegenerate matrix-unit pairing')
            inv=inverse_matrix(pairing)
            for s,row in zip(group,inv):
                duals[s]=clean(dict(zip(generators,row)))
        require(len(vectors)==obj['tube_module_dimension'],'simple module dimension')
        units={}
        for r,s in itertools.product(range(len(vectors)),repeat=2):
            units[r,s]=self.product(vectors[r],duals[s])
        trace={}
        for r in range(len(vectors)):trace=add(trace,units[r,r])
        require(trace==e,'matrix-unit diagonal sum recovers certified central idempotent')
        return labels,units

    def general_half_braiding(self,oid):
        labels,units=self.matrix_units(oid)
        d=sum((self.dims[z] for z,_ in labels),ZERO)
        gamma={}; rows={};cols={}
        for b,q in itertools.product(LABELS,repeat=2):
            rows[b,q]=[(z,k,i) for z,k in labels for i in range(1,self.cat.n(z,b,q)+1)]
            cols[b,q]=[(z,k,i) for z,k in labels for i in range(1,self.cat.n(b,z,q)+1)]
            if rows[b,q]:gamma[b,q]=[[ZERO for _ in cols[b,q]] for _ in rows[b,q]]
        for (r,s),v in units.items():
            zr,kr=labels[r];zs,ks=labels[s]
            for j,x in v.items():
                source,target,b,q,mu,nu=self.tube.basis[j]
                require((LABELS[source-1],LABELS[target-1])==(zs,zr),'matrix-unit boundary support')
                b,q=LABELS[b-1],LABELS[q-1]
                coefficient=mul(mul(self.G,self.dims[zs]),power(mul(d,self.dims[b]),-1))
                ri=rows[b,q].index((zr,kr,nu));ci=cols[b,q].index((zs,ks,mu))
                gamma[b,q][ri][ci]=mul(coefficient,x)
        for q in LABELS:
            if ('1',q) in gamma:require(gamma['1',q]==identity(len(rows['1',q])),'half-braiding unit')
        return labels,gamma,rows,cols

    def coherence(self,labels,gamma,rows,cols,generators):
        indices_r={key:{x:i for i,x in enumerate(v)} for key,v in rows.items()}
        indices_c={key:{x:i for i,x in enumerate(v)} for key,v in cols.items()}
        def entry(a,q,z,k,nu,w,l,mu):
            return gamma[a,q][indices_r[a,q][z,k,nu]][indices_c[a,q][w,l,mu]]
        def associator(a,b,c,d):
            # Exactly one input is the formal direct-sum object '*'.
            left=[];right=[];f=[];fi=[]
            blocks=[]
            for z,k in labels:
                args=tuple(z if x=='*' else x for x in (a,b,c))+(d,)
                ll,rr,ff=self.cat.block(*args)
                blocks.append((len(left),len(right),ff,self.inverse_F(*args) if ff else []))
                left.extend((z,k,e,i,j) for e,i,j in ll)
                right.extend((z,k,e,i,j) for e,i,j in rr)
            f=[[ZERO for _ in right] for _ in left]
            fi=[[ZERO for _ in left] for _ in right]
            for l,r,ff,ii in blocks:
                for i,row in enumerate(ff):
                    for j,x in enumerate(row):f[l+i][r+j]=x
                for i,row in enumerate(ii):
                    for j,x in enumerate(row):fi[r+i][l+j]=x
            return left,right,f,fi
        count=coordinates=0
        for a,b,d in itertools.product(generators,LABELS,LABELS):
            l1,r1,f1,fi1=associator('*',a,b,d)
            if not l1:continue
            l2,r2,f2,fi2=associator(a,'*',b,d)
            l3,r3,f3,fi3=associator(a,b,'*',d)
            ga=[[entry(a,e,z,k,mu,w,l,i) if e==f and nu==j else ZERO
                 for w,l,f,i,j in l2] for z,k,e,mu,nu in l1]
            gb=[[entry(b,f,z,k,mu,w,l,i) if f==e and nu==j else ZERO
                 for w,l,e,i,j in r3] for z,k,f,mu,nu in r2]
            direct=[[entry(e,d,z,k,nu,w,l,j) if e==f and mu==i else ZERO
                     for w,l,f,i,j in l3] for z,k,e,mu,nu in r1]
            actual=mm(mm(mm(mm(fi1,ga),f2),gb),fi3)
            require(actual==direct,'half-braiding coherence '+str((a,b,d)))
            count+=1;coordinates+=len(direct)**2
        return {'coherence_blocks':count,'coherence_coordinates':coordinates,'first_inputs':generators}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--objects',type=int,nargs='+',default=[12])
    parser.add_argument('--generators',nargs='+',default=LABELS)
    parser.add_argument('--output',type=Path,required=True)
    a=parser.parse_args();started=time.perf_counter();c=Coordinates();result=[]
    print('parent and certified tube inputs loaded',flush=True)
    for oid in a.objects:
        stamp=time.perf_counter()
        labels,gamma,rows,cols=c.general_half_braiding(oid)
        print('matrix units and half-braiding extracted',oid,'seconds',time.perf_counter()-stamp,flush=True)
        checked=c.coherence(labels,gamma,rows,cols,a.generators)
        result.append({'centre_id':oid,'restriction_copies':labels,'checks':checked,
                       'half_braiding':[{'with':b,'outcome':q,'rows':rows[b,q],'columns':cols[b,q],
                                         'matrix':[[encode(x) for x in row] for row in g]}
                                        for (b,q),g in gamma.items()],
                       'elapsed_seconds':time.perf_counter()-stamp})
        payload={'schema':'rprime4-centre-half-braiding-v2','script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 'quadratic_splitting_discriminant':kencode(Quadratic.delta),
                 'input_sha256':c.hashes,'objects':result,'elapsed_seconds':time.perf_counter()-started}
        a.output.parent.mkdir(parents=True,exist_ok=True)
        a.output.write_text(json.dumps(payload,separators=(',',':'))+'\n')
        print('exact coherence passed',oid,checked,flush=True)


if __name__=='__main__':main()
