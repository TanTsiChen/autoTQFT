"""Compact centre coordinates and their induced F/R, with full multiplicities.

These formulas generalize the retained rank-26 coordinate calculation. Input
objects and inclusions remain proposals until verification.centre checks them.
No tube-spectrum labels, saved check flags or producer modules are consulted.
"""
from functools import lru_cache
from itertools import product

from autotqft.backends.fusion_coordinates import require
from autotqft.backends.quadratic_coordinates import QuadraticCoordinates


class CentralObject:
    def __init__(self,parent,label,copies,gamma=None):
        self.parent,self.label=parent,label
        self.copies=tuple(tuple(v) for v in copies)
        require(self.copies and len(set(self.copies))==len(self.copies),'nonempty distinct restriction copies required')
        require(all(len(v)==2 and v[0] in parent.labels and type(v[1]) is int and v[1]>=0
                    for v in self.copies),'invalid restriction copy')
        self.by_parent={q:[k for z,k in self.copies if z==q] for q in parent.labels}
        require(all(v==list(range(len(v))) for v in self.by_parent.values()),'restriction copies must be consecutively indexed')
        self.index={v:i for i,v in enumerate(self.copies)}
        self.gamma={} if gamma is None else gamma
        self.rows=lru_cache(maxsize=None)(self.rows)
        self.cols=lru_cache(maxsize=None)(self.cols)

    def rows(self,x,q):
        return [(z,k,i) for z,k in self.copies for i in range(1,self.parent.n(z,x,q)+1)]

    def cols(self,x,q):
        return [(z,k,i) for z,k in self.copies for i in range(1,self.parent.n(x,z,q)+1)]


class CentreCoordinates:
    def __init__(self,parent,data,pairs):
        self.parent=parent
        require(data['conductor']==parent.k.n,'centre and parent coefficient fields differ')
        self.k=QuadraticCoordinates(data['conductor'],data['quadratic_parameter'])
        self.labels=tuple(data['labels']);self.unit=data['unit']
        require(self.labels and all(type(x) in (str,int) for x in self.labels)
                and len(set(self.labels))==len(self.labels),'distinct opaque centre labels required')
        require(type(self.unit) in (str,int) and self.unit in self.labels,'centre tensor unit missing')
        self.N={}
        for a,b,c,n in data['N']:
            require(all(type(x) in (str,int) and x in self.labels for x in (a,b,c))
                    and type(n) is int and n>=0 and (a,b,c) not in self.N,'invalid centre fusion coordinate')
            self.N[a,b,c]=n
        self.objects={}
        for item in data['objects']:
            label=item['label']
            require(type(label) in (str,int) and label in self.labels and label not in self.objects,
                    'unknown or duplicate central object')
            obj=CentralObject(parent,label,item['copies'])
            for block in item['half_braiding']:
                x,q=key=(block['with'],block['outcome'])
                require(x in parent.labels and q in parent.labels and key not in obj.gamma,
                        'unknown or duplicate half-braiding block')
                rows,cols=obj.rows(x,q),obj.cols(x,q)
                require(rows and len(rows)==len(cols),'half-braiding dimensions disagree')
                require(all(isinstance(v,list) and len(v)==3 and type(v[1]) is int and type(v[2]) is int
                            for name in ('rows','columns') for v in block[name]),
                        'half-braiding indices must be exact integers')
                require(block['rows']==[list(v) for v in rows] and block['columns']==[list(v) for v in cols],
                        'half-braiding basis differs from parent fusion coordinates')
                matrix=self.k.matrix(block['matrix'])
                require(len(matrix)==len(rows) and len(matrix[0])==len(cols),'half-braiding matrix size differs')
                obj.gamma[key]=matrix
            require(set(obj.gamma)=={(x,q) for x,q in product(parent.labels,repeat=2) if obj.rows(x,q)},
                    'incomplete half-braiding coordinate domain')
            self.objects[label]=obj
        require(set(self.objects)==set(self.labels),'incomplete central object list')
        self.generators=tuple(data['parent_generators'])
        require(self.generators and len(set(self.generators))==len(self.generators)
                and all(x in parent.labels for x in self.generators),'invalid parent generators')
        generated={parent.unit,*self.generators}
        while True:
            next_set=generated|{z for x in self.generators for y in generated for z in parent.labels if parent.n(x,y,z)}
            if next_set==generated:break
            generated=next_set
        require(generated==set(parent.labels),'declared objects do not tensor-generate the parent')
        for name,size in (('tensor_basis',None),('tensor_index',None),('decomposition',128),('inverse_column',1024)):
            setattr(self,name,lru_cache(maxsize=size)(getattr(self,name)))
        self.inclusions={};self.pairs=set()
        for pair in pairs:self.add_pair(pair)
        require(self.pairs==set(product(self.labels,repeat=2)),'incomplete ordered fusion-pair domain')

    def n(self,a,b,c):return self.N.get((a,b,c),0)

    def tensor_basis(self,a,b,q):
        return [(i,j,mu) for i,(x,_) in enumerate(self.objects[a].copies)
                for j,(y,_) in enumerate(self.objects[b].copies) for mu in range(1,self.parent.n(x,y,q)+1)]

    def tensor_index(self,a,b,q):return {v:i for i,v in enumerate(self.tensor_basis(a,b,q))}

    def add_pair(self,pair):
        a,b=key=(pair['a'],pair['b'])
        require(a in self.labels and b in self.labels and key not in self.pairs,'duplicate or unknown fusion pair')
        spaces={}
        for item in pair['spaces']:
            c=item['c']
            require(c in self.labels and c not in spaces and self.n(a,b,c)>0,'invalid fusion-space outcome')
            variables=[(q,j,h) for q in self.parent.labels for j in range(len(self.tensor_basis(a,b,q)))
                       for h in self.objects[c].by_parent[q]]
            require(all(isinstance(v,list) and len(v)==3 and type(v[1]) is int and type(v[2]) is int
                        for v in item['variables']),'fusion inclusion indices must be exact integers')
            require(item['variables']==[list(v) for v in variables],'fusion inclusion coordinate domain differs')
            require(len(item['basis'])==self.n(a,b,c),'incomplete fusion multiplicity basis')
            for alpha,vector in enumerate(item['basis']):
                by_q={q:{} for q in self.parent.labels};seen=set()
                for index,value in vector:
                    require(type(index) is int and 0<=index<len(variables) and index not in seen,
                            'invalid or duplicate sparse inclusion coordinate')
                    seen.add(index);q,j,h=variables[index]
                    by_q[q][j,h]=self.k.decode(value)
                for q,matrix in by_q.items():self.inclusions[a,b,c,alpha,q]=matrix
            spaces[c]=None
        require(set(spaces)=={c for c in self.labels if self.n(a,b,c)},'fusion outcome coverage differs from N')
        self.pairs.add(key)

    def inclusion(self,a,b,c,alpha,q):return self.inclusions[a,b,c,alpha,q]

    def decomposition(self,a,b,q):
        size=len(self.tensor_basis(a,b,q));labels=[];columns=[];k=self.k
        for c in self.labels:
            for alpha in range(self.n(a,b,c)):
                inc=self.inclusion(a,b,c,alpha,q)
                for h in self.objects[c].by_parent[q]:
                    labels.append((c,alpha,h));columns.append([inc.get((j,h),k.zero) for j in range(size)])
        require(len(columns)==size,'fusion inclusions do not give a complete tensor decomposition')
        matrix=[list(row) for row in zip(*columns)] if columns else []
        inverse=k.inverse(matrix) if matrix else []
        return labels,matrix,inverse

    def inverse_column(self,a,b,q,j):
        labels,_,inverse=self.decomposition(a,b,q)
        return [(label,row[j]) for label,row in zip(labels,inverse) if row[j]]

    def tensor_half_braiding_factors(self,a,b,x,q):
        k,parent=self.k,self.parent;aa,bb=self.objects[a],self.objects[b]
        def associator(position):
            left=[];right=[];blocks=[]
            for i,(pa,_) in enumerate(aa.copies):
                for j,(pb,_) in enumerate(bb.copies):
                    args=((pa,pb,x),(pa,x,pb),(x,pa,pb))[position]+(q,)
                    ll,rr,f=parent.block(*args)
                    blocks.append((len(left),len(right),f,parent.inverse(*args)))
                    left.extend((i,j,e,mu,nu) for e,mu,nu in ll)
                    right.extend((i,j,e,mu,nu) for e,mu,nu in rr)
            f=[[k.zero for _ in right] for _ in left];fi=[[k.zero for _ in left] for _ in right]
            for l,r,ff,ii in blocks:
                for i,row in enumerate(ff):
                    for j,v in enumerate(row):f[l+i][r+j]=v
                for i,row in enumerate(ii):
                    for j,v in enumerate(row):fi[r+i][l+j]=v
            return left,right,f,fi
        inverses={key:k.inverse(g) for key,g in bb.gamma.items() if key[0]==x}
        def entry(o,outcome,out,nu,inp,mu,inverse=False):
            z,h=o.copies[out];w,l=o.copies[inp]
            i=o.rows(x,outcome).index((z,h,nu));j=o.cols(x,outcome).index((w,l,mu))
            return inverses[x,outcome][j][i] if inverse else o.gamma[x,outcome][i][j]
        l1,r1,f1,fi1=associator(0)
        if not l1:return None
        l2,r2,f2,fi2=associator(1);l3,r3,f3,fi3=associator(2)
        ga=[[entry(aa,e,i,mu,h,alpha) if j==l and e==f and nu==beta else k.zero
             for h,l,f,alpha,beta in l3] for i,j,e,mu,nu in l2]
        gb=[[entry(bb,e,j,mu,l,alpha) if i==h and e==f and nu==beta else k.zero
             for h,l,f,alpha,beta in r2] for i,j,e,mu,nu in r1]
        gbi=[[entry(bb,e,j,mu,l,alpha,True) if i==h and e==f and nu==beta else k.zero
              for i,j,e,mu,nu in r1] for h,l,f,alpha,beta in r2]
        return {'left':l1,'right':r3,'F1':f1,'Fi1':fi1,'Fi2':fi2,'F3':f3,'Ga':ga,'Gb':gb,'Gbi':gbi}

    def tensor_half_braiding(self,a,b,x):
        k,parent=self.k,self.parent
        obj=CentralObject(parent,(a,b),[(q,h) for q in parent.labels for h in range(len(self.tensor_basis(a,b,q)))])
        for q in parent.labels:
            f=self.tensor_half_braiding_factors(a,b,x,q)
            if f is None:continue
            matrix=k.mm(k.mm(k.mm(k.mm(f['F1'],f['Gb']),f['Fi2']),f['Ga']),f['F3'])
            ri={v:i for i,v in enumerate(obj.rows(x,q))};ci={v:i for i,v in enumerate(obj.cols(x,q))}
            out=[[k.zero for _ in ci] for _ in ri]
            reindex_r=[ri[e,self.tensor_index(a,b,e)[i,j,mu],nu] for i,j,e,mu,nu in f['left']]
            reindex_c=[ci[e,self.tensor_index(a,b,e)[i,j,mu],nu] for i,j,e,mu,nu in f['right']]
            for i,row in enumerate(matrix):
                for j,v in enumerate(row):
                    if v:out[reindex_r[i]][reindex_c[j]]=v
            obj.gamma[x,q]=out
        return obj

    def equations(self,target,source,x,variables):
        k=self.k;index={v:i for i,v in enumerate(variables)}
        for q in self.parent.labels:
            if not target.rows(x,q) or not source.cols(x,q):continue
            sr={v:i for i,v in enumerate(source.rows(x,q))};tc={v:i for i,v in enumerate(target.cols(x,q))}
            for i,(z,j,nu) in enumerate(target.rows(x,q)):
                for h,(w,l,mu) in enumerate(source.cols(x,q)):
                    row={}
                    for t in source.by_parent[z]:
                        value=source.gamma[x,q][sr[z,t,nu]][h]
                        if value:row[index[z,j,t]]=value
                    for t in target.by_parent[w]:
                        value=target.gamma[x,q][i][tc[w,t,mu]]
                        if value:
                            column=index[w,t,l];row[column]=row.get(column,k.zero)-value
                    if row:yield {j:v for j,v in row.items() if v}

    def braid(self,a,b,q):
        aa,bb=self.objects[a],self.objects[b];out={}
        for j,(ai,bi,mu) in enumerate(self.tensor_basis(a,b,q)):
            x,_=aa.copies[ai];y,h=bb.copies[bi]
            col=bb.cols(x,q).index((y,h,mu))
            for (z,l,nu),row in zip(bb.rows(x,q),bb.gamma[x,q]):
                if row[col]:out[self.tensor_index(b,a,q)[bb.index[z,l],ai,nu],j]=row[col]
        return out

    def R(self,a,b,c):
        k=self.k;n=self.n(a,b,c)
        require(n==self.n(b,a,c)>0,'nonempty compatible braiding block required')
        result=[[None]*n for _ in range(n)];obj=self.objects[c]
        for q in self.parent.labels:
            if not obj.by_parent[q]:continue
            braid=self.braid(a,b,q)
            for alpha in range(n):
                inclusion=self.inclusion(a,b,c,alpha,q);image={}
                for (i,j),v in braid.items():
                    for h in obj.by_parent[q]:
                        t=inclusion.get((j,h),k.zero)
                        if t:image[i,h]=image.get((i,h),k.zero)+k.mul(v,t)
                coefficients={}
                for (i,h),v in image.items():
                    if v:
                        for (d,beta,l),w in self.inverse_column(b,a,q,i):
                            key=(d,beta,l,h);coefficients[key]=coefficients.get(key,k.zero)+k.mul(w,v)
                for (d,beta,l,h),v in coefficients.items():
                    if d!=c or l!=h:require(not v,'braiding fails central Schur identity')
                for beta,h in product(range(n),obj.by_parent[q]):
                    value=coefficients.get((c,beta,h,h),k.zero)
                    if result[beta][alpha] is None:result[beta][alpha]=value
                    else:require(result[beta][alpha]==value,'R depends on parent restriction copy')
        require(all(v is not None for row in result for v in row),'incomplete R reconstruction')
        return result

    def F(self,a,b,c,d):
        k=self.k
        left=[(e,i,j) for e in self.labels for i in range(self.n(a,b,e)) for j in range(self.n(e,c,d))]
        right=[(e,i,j) for e in self.labels for i in range(self.n(b,c,e)) for j in range(self.n(a,e,d))]
        require(len(left)==len(right)>0,'nonempty associative F block required')
        result=[[None]*len(right) for _ in left]
        for q in self.parent.labels:
            for u in self.objects[d].by_parent[q]:
                for col,(f,alpha,beta) in enumerate(right):
                    right_vector={}
                    for (j,copy),v in self.inclusion(a,f,d,beta,q).items():
                        if copy!=u:continue
                        ai,fi,nu=self.tensor_basis(a,f,q)[j];z,fcopy=self.objects[f].copies[fi]
                        for (t,fc),w in self.inclusion(b,c,f,alpha,z).items():
                            if fc==fcopy:
                                bi,ci,mu=self.tensor_basis(b,c,z)[t];key=ai,bi,ci,z,mu,nu
                                right_vector[key]=right_vector.get(key,k.zero)+k.mul(v,w)
                    left_vector={}
                    for (ai,bi,ci,z,mu,nu),v in right_vector.items():
                        pa=self.objects[a].copies[ai][0];pb=self.objects[b].copies[bi][0];pc=self.objects[c].copies[ci][0]
                        ll,rr,fmat=self.parent.block(pa,pb,pc,q);j=rr.index((z,mu,nu))
                        for (e,h,l),row in zip(ll,fmat):
                            if row[j]:
                                key=ai,bi,ci,e,h,l;left_vector[key]=left_vector.get(key,k.zero)+k.mul(row[j],v)
                    coefficients={}
                    for (ai,bi,ci,e,mu,nu),v in left_vector.items():
                        if not v:continue
                        j=self.tensor_index(a,b,e)[ai,bi,mu]
                        for (ebulk,h,ecopy),w in self.inverse_column(a,b,e,j):
                            ei=self.objects[ebulk].index[e,ecopy];t=self.tensor_index(ebulk,c,q)[ei,ci,nu]
                            vw=k.mul(v,w)
                            for (dbulk,l,dcopy),z in self.inverse_column(ebulk,c,q,t):
                                key=ebulk,h,l,dbulk,dcopy
                                coefficients[key]=coefficients.get(key,k.zero)+k.mul(vw,z)
                    for (_,_,_,dbulk,dcopy),v in coefficients.items():
                        if dbulk!=d or dcopy!=u:require(not v,'associator fails central Schur identity')
                    for row,(e,h,l) in enumerate(left):
                        value=coefficients.get((e,h,l,d,u),k.zero)
                        if result[row][col] is None:result[row][col]=value
                        else:require(result[row][col]==value,'F depends on parent restriction copy')
        require(all(v is not None for row in result for v in row),'incomplete F reconstruction')
        require(k.mm(k.inverse(result),result)==k.eye(len(result)),'derived associator is not invertible')
        return left,right,result
