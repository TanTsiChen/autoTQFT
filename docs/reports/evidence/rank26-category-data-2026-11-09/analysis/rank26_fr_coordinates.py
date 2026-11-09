"""Generate exact F and R blocks from verified centre fusion inclusions.

F has left-tree rows and right-tree columns, matching the parent certificate.
R maps Hom(c,a tensor b) to Hom(c,b tensor a). These are generally nonorthonormal
bases; Euclidean matrix unitarity is not an acceptance criterion in this gauge.
"""
import argparse
from functools import lru_cache
import hashlib
import itertools
import json
import lzma
from pathlib import Path
import time

from rank26_fusion_coordinates import (Fusion, ROOT, LABELS, ZERO, ONE,
    field_decode, encode, mul, power, mm, inverse_matrix, require, identity, read)
from rank26_centre_coordinates import W


class FR(Fusion):
    def __init__(self,half_braidings,paths,pair_filter=None):
        super().__init__(half_braidings);self.pairs={};self.basis_hashes={};self.pair_paths={}
        for path in paths:
            raw=path.read_bytes();saved=json.loads(lzma.decompress(raw) if path.suffix=='.xz' else raw)
            require(saved['half_braidings_sha256']==self.source_sha256,'fusion bases bind to half-braidings')
            self.basis_hashes[path.name]=hashlib.sha256(raw).hexdigest()
            for pair in saved['pairs']:
                key=pair['a'],pair['b']
                if pair_filter is not None and not pair_filter(key):continue
                if key in self.pairs:require(self.pairs[key]==pair,'duplicate pair consistency')
                self.pairs[key]=pair
                self.pair_paths[key]=str(path)

    def verify_pair(self,a,b):
        """Check stored bases without rerunning the search that found them."""
        p=self.tensor_half_braiding(a,b,'X');pair=self.pairs[a,b];counts=0
        require([s['c'] for s in pair['spaces']]==[c for c in self.ids if self.N[a-1][b-1][c-1]],
                'fusion-space coverage')
        for item in pair['spaces']:
            c=self.objects[item['c']]
            variables=[(q,j,k) for q in LABELS for j in p.by_parent[q] for k in c.by_parent[q]]
            require(variables==[tuple(v) for v in item['variables']],'fusion-coordinate domain')
            vectors=[]
            for row in item['basis']:
                require(len({j for j,_ in row})==len(row),'unique sparse coordinate indices')
                require(all(0<=j<len(variables) for j,_ in row),'fusion-coordinate bounds')
                vectors.append({j:field_decode(v) for j,v in row})
            require(len(vectors)==self.N[a-1][b-1][c.oid-1],'fusion-space basis size')
            for row in self.equations(p,c,'X',variables):
                for v in vectors:
                    require(not sum((mul(co,v.get(j,ZERO)) for j,co in row.items()),ZERO),
                            'stored inclusion commutes with the generating half-braiding')
                counts+=1
        for q in LABELS:
            labels,d,di=self.decomposition(a,b,q)
            if d:require(mm(di,d)==identity(len(d)),'stored inclusions give complete decomposition')
        return counts

    @lru_cache(None)
    def inclusion(self,a,b,c,alpha,q):
        item=next(v for v in self.pairs[a,b]['spaces'] if v['c']==c)
        variables=item['variables'];out={}
        for j,value in item['basis'][alpha]:
            z,row,col=variables[j]
            if z==q:out[row,col]=field_decode(value)
        return out

    @lru_cache(None)
    def decomposition(self,a,b,q):
        size=len(self.tensor_basis(a,b,q));labels=[];columns=[]
        for item in self.pairs[a,b]['spaces']:
            c=item['c'];obj=self.objects[c]
            for alpha in range(len(item['basis'])):
                inc=self.inclusion(a,b,c,alpha,q)
                for k in obj.by_parent[q]:
                    labels.append((c,alpha,k));columns.append([inc.get((j,k),ZERO) for j in range(size)])
        require(len(columns)==size,'complete decomposition matrix dimensions')
        d=[list(row) for row in zip(*columns)] if columns else []
        inverse=inverse_matrix(d) if d else []
        return labels,d,inverse

    @lru_cache(None)
    def inverse_column(self,a,b,q,j):
        labels,_,inverse=self.decomposition(a,b,q)
        return [(label,row[j]) for label,row in zip(labels,inverse) if row[j]]

    @lru_cache(None)
    def object_index(self,a):return {x:i for i,x in enumerate(self.objects[a].labels)}

    def braid(self,a,b,q):
        aa,bb=self.objects[a],self.objects[b];out={}
        for j,(ai,bi,mu) in enumerate(self.tensor_basis(a,b,q)):
            x,_=aa.labels[ai];y,k=bb.labels[bi]
            col=bb.cols(x,q).index((y,k,mu))
            for (z,l,nu),row in zip(bb.rows(x,q),bb.gamma[x,q]):
                value=row[col]
                if value:
                    bj=self.object_index(b)[z,l]
                    out[self.tensor_index(b,a,q)[bj,ai,nu],j]=value
        return out

    @lru_cache(maxsize=256)
    def R(self,a,b,c):
        n=self.N[a-1][b-1][c-1]
        require(n>0,'nonempty R block')
        result=[[None]*n for _ in range(n)]
        for q in LABELS:
            obj=self.objects[c]
            if not obj.by_parent[q]:continue
            br=self.braid(a,b,q)
            for alpha in range(n):
                inc=self.inclusion(a,b,c,alpha,q);image={}
                for (i,j),v in br.items():
                    for k in obj.by_parent[q]:
                        t=inc.get((j,k),ZERO)
                        if t:image[i,k]=image.get((i,k),ZERO)+mul(v,t)
                coefficients={}
                for (i,k),v in image.items():
                    if not v:continue
                    for (d,beta,l),w in self.inverse_column(b,a,q,i):
                        key=(d,beta,l,k);coefficients[key]=coefficients.get(key,ZERO)+mul(w,v)
                for (d,beta,l,k),v in coefficients.items():
                    if d!=c or l!=k:require(not v,'braiding is a centre morphism')
                for beta,k in itertools.product(range(n),obj.by_parent[q]):
                    value=coefficients.get((c,beta,k,k),ZERO)
                    if result[beta][alpha] is None:result[beta][alpha]=value
                    else:require(result[beta][alpha]==value,'Schur scalar independent of parent summand')
        require(all(v is not None for row in result for v in row),'complete R coordinates')
        return result

    @lru_cache(maxsize=32)
    def F(self,a,b,c,d):
        left=[(e,i,j) for e in self.ids for i in range(self.N[a-1][b-1][e-1])
              for j in range(self.N[e-1][c-1][d-1])]
        right=[(f,k,l) for f in self.ids for k in range(self.N[b-1][c-1][f-1])
               for l in range(self.N[a-1][f-1][d-1])]
        require(len(left)==len(right)>0,'nonempty associative F block')
        result=[[None]*len(right) for _ in left]
        for q in LABELS:
            for u in self.objects[d].by_parent[q]:
                for column,(f,k,l) in enumerate(right):
                    right_vector={}
                    for (j,dcopy),v in self.inclusion(a,f,d,l,q).items():
                        if dcopy!=u:continue
                        ai,fi,nu=self.tensor_basis(a,f,q)[j]
                        z,fcopy=self.objects[f].labels[fi]
                        for (t,fc),w in self.inclusion(b,c,f,k,z).items():
                            if fc!=fcopy:continue
                            bi,ci,mu=self.tensor_basis(b,c,z)[t]
                            key=ai,bi,ci,z,mu,nu
                            right_vector[key]=right_vector.get(key,ZERO)+mul(v,w)
                    left_vector={}
                    for (ai,bi,ci,z,mu,nu),v in right_vector.items():
                        pa=self.objects[a].labels[ai][0];pb=self.objects[b].labels[bi][0];pc=self.objects[c].labels[ci][0]
                        ll,rr,ff=self.cat.block(pa,pb,pc,q);j=rr.index((z,mu,nu))
                        for (e,alpha,beta),row in zip(ll,ff):
                            if row[j]:
                                key=ai,bi,ci,e,alpha,beta
                                left_vector[key]=left_vector.get(key,ZERO)+mul(row[j],v)
                    coefficients={}
                    for (ai,bi,ci,e,mu,nu),v in left_vector.items():
                        if not v:continue
                        j=self.tensor_index(a,b,e)[ai,bi,mu]
                        for (ebulk,alpha,ecopy),w in self.inverse_column(a,b,e,j):
                            ei=self.object_index(ebulk)[e,ecopy]
                            t=self.tensor_index(ebulk,c,q)[ei,ci,nu]
                            vw=mul(v,w)
                            for (dbulk,beta,dcopy),h in self.inverse_column(ebulk,c,q,t):
                                key=ebulk,alpha,beta,dbulk,dcopy
                                coefficients[key]=coefficients.get(key,ZERO)+mul(vw,h)
                    for (_,_,_,dbulk,dcopy),v in coefficients.items():
                        if dbulk!=d or dcopy!=u:require(not v,'associator is a centre morphism')
                    for row,(e,i,j) in enumerate(left):
                        value=coefficients.get((e,i,j,d,u),ZERO)
                        if result[row][column] is None:result[row][column]=value
                        else:require(result[row][column]==value,'F Schur scalar independent of parent summand')
        require(all(v is not None for row in result for v in row),'complete F coordinates')
        require(mm(inverse_matrix(result),result)==identity(len(result)),'invertible F block')
        return left,right,result

    def pentagon(self,a,b,c,d,u):
        n=lambda x,y,z:self.N[x-1][y-1][z-1]
        # P0=(((ab)e c)f d), P1=((a (bc)g)f d),
        # P2=(a ((bc)g d)h), P3=(a (b (cd)j)h), P4=((ab)e (cd)j).
        p0=[(e,i,f,k,l) for e in self.ids for i in range(n(a,b,e))
            for f in self.ids for k in range(n(e,c,f)) for l in range(n(f,d,u))]
        p1=[(g,i,f,k,l) for g in self.ids for i in range(n(b,c,g))
            for f in self.ids for k in range(n(a,g,f)) for l in range(n(f,d,u))]
        p2=[(g,i,h,k,l) for g in self.ids for i in range(n(b,c,g))
            for h in self.ids for k in range(n(g,d,h)) for l in range(n(a,h,u))]
        p3=[(j,i,h,k,l) for j in self.ids for i in range(n(c,d,j))
            for h in self.ids for k in range(n(b,j,h)) for l in range(n(a,h,u))]
        p4=[(e,i,j,k,l) for e in self.ids for i in range(n(a,b,e))
            for j in self.ids for k in range(n(c,d,j)) for l in range(n(e,j,u))]
        require(len({len(p) for p in (p0,p1,p2,p3,p4)})==1 and p0,'pentagon state-space dimensions')
        def f(x,y,z,t,left,right):
            ll,rr,m=self.F(x,y,z,t)
            return m[ll.index(left)][rr.index(right)]
        m01=[[f(a,b,c,v,(e,i,k),(g,j,h)) if v==w and l==s else ZERO
              for g,j,w,h,s in p1] for e,i,v,k,l in p0]
        m12=[[f(a,g,d,u,(v,k,l),(h,t,s)) if g==gg and i==j else ZERO
              for gg,j,h,t,s in p2] for g,i,v,k,l in p1]
        m23=[[f(b,c,d,h,(g,i,k),(j,t,s)) if h==hh and l==v else ZERO
              for j,t,hh,s,v in p3] for g,i,h,k,l in p2]
        m04=[[f(e,c,d,u,(v,k,l),(j,t,s)) if e==ee and i==ii else ZERO
              for ee,ii,j,t,s in p4] for e,i,v,k,l in p0]
        m43=[[f(a,b,j,u,(e,i,l),(h,s,v)) if j==jj and k==t else ZERO
              for jj,t,h,s,v in p3] for e,i,j,k,l in p4]
        require(mm(mm(m01,m12),m23)==mm(m04,m43),'explicit derived pentagon equation')
        return {'inputs':[a,b,c,d],'total':u,'dimension':len(p0)}

    def hexagons(self,a,b,c,d):
        labc,rabc,fabc=self.F(a,b,c,d)
        lbac,rbac,fbac=self.F(b,a,c,d)
        lbca,rbca,fbca=self.F(b,c,a,d)
        lacb,racb,facb=self.F(a,c,b,d)
        lcab,rcab,fcab=self.F(c,a,b,d)
        # Moving a past b and c, individually or after fusing b,c.
        rab=[[self.R(a,b,e)[k][i] if e==f and j==l else ZERO
              for f,i,j in labc] for e,k,l in lbac]
        rac_inner=[[self.R(a,c,e)[k][i] if e==f and j==l else ZERO
                    for f,i,j in rbac] for e,k,l in rbca]
        raf=[[self.R(a,e,d)[l][j] if e==f and k==i else ZERO
              for f,i,j in rabc] for e,k,l in lbca]
        require(mm(mm(inverse_matrix(fbca),raf),inverse_matrix(fabc))==
                mm(mm(rac_inner,inverse_matrix(fbac)),rab),'first derived hexagon equation')
        # Moving c past the pair a,b, with both resolutions retained.
        rbc=[[self.R(b,c,e)[k][i] if e==f and j==l else ZERO
              for f,i,j in rabc] for e,k,l in racb]
        rac=[[self.R(a,c,e)[k][i] if e==f and j==l else ZERO
              for f,i,j in lacb] for e,k,l in lcab]
        rec=[[self.R(e,c,d)[l][j] if e==f and k==i else ZERO
              for f,i,j in labc] for e,k,l in rcab]
        require(rec==mm(mm(mm(mm(inverse_matrix(fcab),rac),facb),rbc),inverse_matrix(fabc)),
                'second derived hexagon equation')
        return {'inputs':[a,b,c],'total':d,'dimension':len(labc),'hexagons':2}

    def check_braid(self,a,d):
        left,right,f=self.F(a,a,a,d);fi=inverse_matrix(f)
        r={e:self.R(a,a,e) for e in self.ids if self.N[a-1][a-1][e-1]}
        A=[[r[e][i][k] if e==g and j==l else ZERO for g,k,l in left] for e,i,j in left]
        middle=[[r[e][i][k] if e==g and j==l else ZERO for g,k,l in right] for e,i,j in right]
        B=mm(mm(f,middle),fi)
        require(mm(mm(A,B),A)==mm(mm(B,A),B),'Yang--Baxter equation in derived fusion basis')
        w=mm(A,inverse_matrix(B));comm=mm(mm(mm(A,B),inverse_matrix(A)),inverse_matrix(B))
        tr=lambda m:sum((row[i] for i,row in enumerate(m)),ZERO)
        return {'anyon':a,'total':d,'dimension':len(left),'left_basis':left,'right_basis':right,
                'F':[[encode(v) for v in row] for row in f],
                'R_aa':{str(e):[[encode(v) for v in row] for row in m] for e,m in r.items()},
                'trace_AB_inverse_squared':encode(tr(mm(w,w))),
                'trace_commutator':encode(tr(comm))}


def main():
    p=argparse.ArgumentParser();p.add_argument('--objects',type=int,nargs='+',required=True)
    p.add_argument('--half-braidings',type=Path,default=ROOT/'source-data/rank26-centre-all26-20261108.json')
    p.add_argument('--bases',type=Path,nargs='+',required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--totals',type=int,nargs='+',default=[6])
    a=p.parse_args();started=time.perf_counter();f=FR(a.half_braidings,a.bases)
    blocks=[f.check_braid(x,d) for x in a.objects for d in a.totals]
    result={'schema':'rprime4-derived-FR-blocks-v1','script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'half_braidings_sha256':f.source_sha256,'basis_sha256':f.basis_hashes,
            'blocks':blocks,'elapsed_seconds':time.perf_counter()-started}
    a.output.write_text(json.dumps(result,separators=(',',':'))+'\n')
    print('derived F/R and braid checks passed',[(b['anyon'],b['total'],b['dimension']) for b in blocks],flush=True)


if __name__=='__main__':main()
