"""All subgroup/normal-subgroup pairs of six small finite groups.

No character table is imported: conjugacy classes and abelianization are
computed from multiplication. Irrep degrees follow from their count, the
number of linears, and sum of squares; uniqueness is asserted for EVERY use.
This method is only claimed for the groups actually visited.
"""
from itertools import permutations
from collections import Counter
from functools import lru_cache
from math import isqrt
from pathlib import Path
import json
from spectra import Cyclo,spectrum,record

class Group:
    def __init__(self,table,name):
        self.t=table;self.n=len(table);self.name=name;self.e=next(i for i in range(self.n) if all(table[i][j]==j and table[j][i]==j for j in range(self.n)))
        self.inv=[next(j for j in range(self.n) if table[i][j]==self.e and table[j][i]==self.e) for i in range(self.n)]
    def closure(self,gens):
        H={self.e};todo=list(gens)
        while todo:
            x=todo.pop()
            if x in H:continue
            old=list(H);H.add(x)
            for y in old+[x]:todo.extend([self.t[x][y],self.t[y][x]])
        return frozenset(H)
    def conjugate(self,x,g):return self.t[self.t[g][x]][self.inv[g]]
    def classes(self):
        left=set(range(self.n));out=[]
        while left:
            x=min(left);cl={self.conjugate(x,g) for g in range(self.n)};out.append(cl);left-=cl
        return out
    def subgroup(self,H,name=None):
        labels=sorted(H);ix={x:i for i,x in enumerate(labels)}
        return Group([[ix[self.t[x][y]] for y in labels] for x in labels],name or self.name+' subgroup')
    def subgroups(self):
        seen={frozenset([self.e])};todo=list(seen)
        while todo:
            H=todo.pop()
            for x in range(self.n):
                if x in H:continue
                K=self.closure(list(H)+[x])
                if K not in seen:seen.add(K);todo.append(K)
        return sorted(seen,key=lambda H:(len(H),tuple(sorted(H))))
    def quotient(self,N):
        assert all(self.conjugate(x,g) in N for x in N for g in range(self.n))
        cosets=[];lookup={}
        for x in range(self.n):
            if x not in lookup:
                K={self.t[x][n] for n in N};i=len(cosets);cosets.append(K)
                for y in K:lookup[y]=i
        reps=[min(K) for K in cosets]
        return Group([[lookup[self.t[x][y]] for y in reps] for x in reps],self.name+'/N')
    def irrep_degrees(self):
        comms=[self.t[self.t[self.t[x][y]][self.inv[x]]][self.inv[y]] for x in range(self.n) for y in range(self.n)]
        nl=self.n//len(self.closure(comms));k=len(self.classes())
        @lru_cache(None)
        def part(total,count,lo):
            if count==0:return ((),) if total==0 else ()
            ans=[]
            for d in range(lo,isqrt(total//count)+1):
                for tail in part(total-d*d,count-1,d):ans.append((d,)+tail)
            return tuple(ans)
        solutions=part(self.n-nl,k-nl,2)
        assert len(solutions)==1,(self.name,self.n,k,nl,solutions)
        return [1]*nl+list(solutions[0])
    def double_dimensions(self):
        dims=[];rows=[]
        for cl in self.classes():
            x=min(cl);C=self.subgroup({h for h in range(self.n) if self.t[x][h]==self.t[h][x]})
            deg=C.irrep_degrees();dims.extend(len(cl)*d for d in deg)
            rows.append({'class_size':len(cl),'centralizer_order':C.n,'centralizer_irrep_degrees':deg})
        assert sum(d*d for d in dims)==self.n**2
        return dims,rows
    def signature(self):
        orders=[]
        for x in range(self.n):
            y=x;o=1
            while y!=self.e:y=self.t[y][x];o+=1
            orders.append(o)
        return (self.n,tuple(sorted(Counter(orders).items())),tuple(sorted(len(c) for c in self.classes())))

def perm_group(n,even=False,gens=None,name=''):
    if gens:
        def mul(p,q):return tuple(p[q[i]] for i in range(n))
        P={tuple(range(n))};todo=list(gens)
        while todo:
            p=todo.pop()
            if p in P:continue
            old=list(P);P.add(p)
            for q in old+[p]:todo.extend([mul(p,q),mul(q,p)])
        P=sorted(P)
    else:P=[p for p in permutations(range(n)) if not even or sum(p[i]>p[j] for i in range(n) for j in range(i+1,n))%2==0]
    ix={p:i for i,p in enumerate(P)}
    return Group([[ix[tuple(p[q[i]] for i in range(n))] for q in P] for p in P],name)

def quaternion():
    # (sign, unit), units 0=1,1=i,2=j,3=k, lexicographic indices.
    labels=[(s,u) for s in [1,-1] for u in range(4)];ix={x:i for i,x in enumerate(labels)}
    def mul(x,y):
        s,u=x;t,v=y
        if u==0:return s*t,v
        if v==0:return s*t,u
        if u==v:return -s*t,0
        w=6-u-v;eps=1 if (u,v) in [(1,2),(2,3),(3,1)] else -1
        return s*t*eps,w
    return Group([[ix[mul(x,y)] for y in labels] for x in labels],'Q8')

if __name__=='__main__':
    groups=[perm_group(3,name='S3'),perm_group(4,gens=[(1,2,3,0),(0,3,2,1)],name='D4_order8'),quaternion(),
            perm_group(4,even=True,name='A4'),perm_group(4,name='S4'),perm_group(5,even=True,name='A5')]
    names={g.signature():g.name for g in groups}
    records=[];audit=[];pairs=[];F=Cyclo(4)
    for G in groups:
        ds,classes=G.double_dimensions();Hlist=G.subgroups();seen={};pair_count=0;typecount=Counter()
        for Hset in Hlist:
            H=G.subgroup(Hset)
            for N in H.subgroups():
                if not all(H.conjugate(x,g) in N for x in N for g in range(H.n)):continue
                pair_count+=1;Q=H.quotient(N);qd,qclasses=Q.double_dimensions();key=(Q.signature(),tuple(sorted(qd)))
                typecount[str(Q.signature())]+=1
                row_name=seen.get(key,G.name+'_subquotient_'+str(len(seen)+1))
                pairs.append(dict(group=G.name,H=sorted(Hset),N_in_H=sorted(N),H_order=H.n,N_order=len(N),
                                  quotient_order=Q.n,quotient_signature=Q.signature(),certificate_row=row_name))
                if key in seen:continue
                seen[key]=row_name
                qname=names.get(Q.signature())
                if qname is None:
                    deg=Q.irrep_degrees()
                    if all(d==1 for d in deg):
                        largest_order=max(o for o,multiplicity in Q.signature()[1])
                        qname=('C'+str(Q.n)) if largest_order==Q.n else 'V4'
                    else:
                        assert Q.n==10
                        qname='D10_order10'
                # Abelian groups of a fixed order share the double spectrum, but
                # distinct signatures are retained and numbered.
                rec=record(G.name+'_subquotient_'+str(len(seen)),'untwisted group-centre subquotient',
                           spectrum(F,[F.K.convert(d*d) for d in ds]),spectrum(F,[F.K.convert(d*d) for d in qd]),F,
                           group=G.name,child_group=qname,group_order=G.n,H_order=H.n,N_order=len(N),quotient_order=Q.n,
                           algebra_dimension=G.n//Q.n,child_nonpointed=any(d>1 for d in qd),
                           evidence='Realized: electric Fun(G/H), followed by braided group algebra C[N], N normal in H.',
                           representative_H=sorted(Hset),representative_N_in_H=sorted(N),
                           parent_class_table=classes,child_class_table=qclasses,
                           parent_dimensions=ds,child_dimensions=qd)
                records.append(rec)
        audit.append(dict(group=G.name,subgroups=len(Hlist),normal_pairs=pair_count,distinct_quotient_signatures=len(seen),
                          method='All subgroups and all their normal subgroups, no cocycle/twisted-algebra exhaustion'))
        print(G.name,'subgroups',len(Hlist),'pairs',pair_count,'quotients',len(seen),flush=True)
    assert all(r['certificate']['status']=='PASS' for r in records)
    Path('results/group_centres.json').write_text(json.dumps(records,indent=2)+'\n')
    Path('results/group_pairs.json').write_text(json.dumps(pairs,indent=2)+'\n')
    Path('results/group_enumeration.json').write_text(json.dumps(audit,indent=2)+'\n')
