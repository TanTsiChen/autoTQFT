"""Reproduce exact round-2 card data. Run from the repository root."""
from pathlib import Path
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import gcd, lcm, prod
import hashlib
import json
import platform
import sys
import sympy as sp
import numpy as np
from exact import (Cyclotomic, su2_fusion, su2_data, su3_labels,
                   su3_fusion, su3_data, audit_fusion, ty_fusion)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results'
OUT.mkdir(exist_ok=True)


def save(name,data):
    (OUT/name).write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')


def sparse(n):
    return [[int(i),int(j),int(k),int(n[i,j,k])] for i,j,k in zip(*np.nonzero(n))]


def su2_z(k,kind):
    z = np.zeros((k+1,k+1),dtype=np.int64)
    if kind == 'A':
        return np.eye(k+1,dtype=np.int64)
    if kind == 'D':
        if k%4 == 0:
            for i in range(0,k//2,2):
                for a,b in product([i,k-i],repeat=2):
                    z[a,b] += 1
            z[k//2,k//2] = 2
        else:
            for i in range(k+1):
                z[i, i if i%2 == 0 else k-i] = 1
        return z
    if kind == 'E6':
        blocks = [[0,6],[3,7],[4,10]]
    elif kind == 'E8':
        blocks = [[0,10,18,28],[6,12,16,22]]
    elif kind == 'E7':
        for block in [[0,16],[4,12],[6,10],[8]]:
            for a,b in product(block,repeat=2):
                z[a,b] += 1
        for a in [2,14]:
            z[a,8] = z[8,a] = 1
        return z
    else:
        raise ValueError(kind)
    for block in blocks:
        for a,b in product(block,repeat=2):
            z[a,b] += 1
    return z


def check_su2_modular(k,z):
    f = Cyclotomic(4*(k+2))
    # Common normalization of S is irrelevant to commutation.
    s = [[f.sub(f.z(2*(i+1)*(j+1)),f.z(-2*(i+1)*(j+1)))
          for j in range(k+1)] for i in range(k+1)]
    h = su2_data(k)[2]
    for i in range(k+1):
        for j in range(k+1):
            assert not z[i,j] or h[i] == h[j]
            lhs = f.sum(f.scale(s[i][a],int(z[a,j])) for a in range(k+1) if z[a,j])
            rhs = f.sum(f.scale(s[a][j],int(z[i,a])) for a in range(k+1) if z[i,a])
            assert lhs == rhs
    assert z[0,0] == 1


def su2_modular_invariants():
    data=[]
    for k in range(1,29):
        kinds=['A']
        if k>=4 and k%2==0:
            kinds+=['D']
        kinds += {10:['E6'],16:['E7'],28:['E8']}.get(k,[])
        for kind in kinds:
            z=su2_z(k,kind)
            check_su2_modular(k,z)
            row={'level':k,'type':kind,'rank_bulk':k+1,
                 'Z':z.tolist(),'rank_modules':int(np.trace(z)),
                 'rank_bimodules':int(np.sum(z*z)),
                 'vacuum_row':z[0].tolist(),'ST_checked':True}
            if (k,kind)==(6,'D'):
                v=np.zeros(7,dtype=np.int64);v[1]=1;v[5]=-1
                assert int(v@z@v)==-2
                row['negative_quadratic_form']={'vector':v.tolist(),'value':-2}
            data.append(row)
    save('su2_modular_invariants.json',data)
    return data


def ade_boundaries():
    data=[]
    for kind,k,r,branch in [('E6',10,6,2),('E8',28,8,2)]:
        g=np.zeros((r,r),dtype=np.int64)
        for i in range(r-2):
            g[i,i+1]=g[i+1,i]=1
        g[branch,r-1]=g[r-1,branch]=1
        nim=[np.eye(r,dtype=np.int64),g]
        for j in range(1,k+1):
            nim.append(g@nim[-1]-nim[-2])
        assert all(x.min()>=0 for x in nim[:-1])
        assert not nim[-1].any()
        # Test the entire SU(2) fusion representation, not just its recurrence.
        n=su2_fusion(k)
        for i in range(k+1):
            for j in range(k+1):
                assert np.array_equal(nim[i]@nim[j],sum((nim[t]*int(n[i,j,t])
                    for t in range(k+1)),np.zeros((r,r),dtype=np.int64)))
        witnesses=[]
        for unit in range(r):
            powers=[sp.eye(r)]
            for j in range(1,r):powers.append(powers[-1]*sp.Matrix(g))
            krylov=sp.Matrix.hstack(*[p[:,unit] for p in powers])
            if krylov.det()==0:continue
            inv=krylov.inv()
            mats=[]
            for a in range(r):
                m=sum((powers[j]*inv[j,a] for j in range(r)),sp.zeros(r))
                if any(x.q!=1 or x<0 for x in m):break
                mats.append(np.array(m.tolist(),dtype=np.int64))
            if len(mats)!=r:continue
            # Move the unit to index zero and orient N[a,b,c] consistently.
            order=[unit]+[a for a in range(r) if a!=unit]
            tensor=np.array([m.T for m in mats],dtype=np.int64)
            tensor=tensor[np.ix_(order,order,order)]
            audit_fusion(tensor)
            a=[int(nim[j][unit,unit]) for j in range(k+1)]
            expected={10:[0,6],28:[0,10,18,28]}[k]
            if [j for j,x in enumerate(a) if x]!=expected:continue
            induction=np.array([[int(nim[j][unit,t]) for t in order]
                                for j in range(k+1)],dtype=np.int64)
            for i,j in product(range(k+1),repeat=2):
                assert np.array_equal(np.einsum('a,b,abc->c',induction[i],induction[j],tensor),
                                      n[i,j]@induction)
            gram=np.einsum('a,iaj->ij',a,n)
            assert np.array_equal(induction@induction.T,gram)
            witnesses.append({'unit_vertex':unit,'algebra_multiplicities':a,
                              'boundary_fusion':sparse(tensor),
                              'induction':induction.tolist(),
                              'boundary_max_multiplicity':int(tensor.max()),
                              'algebra_length':sum(a),'parent_max_multiplicity':1,
                              'all_fusion_identities_checked':True,
                              'induction_homomorphism_checked':True})
        assert witnesses
        data.append({'type':kind,'level':k,'adjacency':g.tolist(),
                     'rank_boundary':r,'nimrep':[x.tolist() for x in nim[:-1]],
                     'witness':witnesses[0]})
    # D4 is the standard TY(Z3) boundary of SU(2)_4.
    n=ty_fusion(3)
    data.append({'type':'D4','level':4,'rank_boundary':4,
                 'witness':{'algebra_length':2,'parent_max_multiplicity':1,
                            'boundary_max_multiplicity':1,'boundary_fusion':sparse(n),
                            'all_fusion_identities_checked':True}})
    save('ade_boundaries.json',data)
    return data


def algebra_record(name,f,d,m,child_dim=None):
    dim=f.sum(f.scale(x,int(n)) for x,n in zip(d,m))
    norm=sum(int(x)**2 for x in m)
    delta=f.sub(dim,f.scalar(norm))
    row={'name':name,'cyclotomic_order':f.order,'multiplicities':m,
         'dim_A':f.text(dim),'dim_A_coordinates':f.coordinates(dim),
         'vacuum_norm_squared':norm,'algebra_length':sum(m),
         'deficit':f.text(delta),'deficit_coordinates':f.coordinates(delta),
         'deficit_zero':delta==f.zero}
    if child_dim is not None:
        total=f.sum(f.mul(x,x) for x in d)
        assert total==f.scale(f.mul(dim,dim),child_dim)
        row['dimension_identity_checked']=True
        row['local_child_dimension']=child_dim
    return row


def wzw_data():
    rows=[];fusion=[]
    for k in range(1,29):
        f,d,h=su2_data(k)
        n=su2_fusion(k)
        # Exact dimension character on the fundamental multiplication suffices
        # because the SU(2) ring is generated by label 1.
        for j in range(k+1):
            assert f.mul(d[1],d[j])==f.sum(f.scale(d[t],int(n[1,j,t]))
                                                 for t in range(k+1) if n[1,j,t])
        fusion.append({'family':'SU2','level':k,'rank':k+1,'max_multiplicity':1,
                       'twists':[str(x) for x in h],
                       'twist_order':lcm(*(x.denominator for x in h)),
                       'cyclotomic_order':f.order,'dimensions':[f.text(x) for x in d]})
        if k%4==0:
            m=[int(j in (0,k)) for j in range(k+1)]
            rows.append(algebra_record(f'SU2_{k}:D',f,d,m))
        if k in (10,28):
            labels={10:[0,6],28:[0,10,18,28]}[k]
            m=[int(j in labels) for j in range(k+1)]
            rows.append(algebra_record(f'SU2_{k}:E',f,d,m))
    eblocks={
        3:[([(0,0),(3,0),(0,3)],1), ([(1,1)],3)],
        5:[([(0,0),(2,2)],1), ([(0,2),(3,2)],1), ([(2,0),(2,3)],1),
           ([(2,1),(0,5)],1), ([(1,2),(5,0)],1), ([(3,0),(0,3)],1)],
        9:[([(0,0),(9,0),(0,9),(4,4),(4,1),(1,4)],1),
           ([(2,2),(2,5),(5,2)],2)],
        21:[([(0,0),(21,0),(0,21),(4,4),(13,4),(4,13),
              (6,6),(9,6),(6,9),(10,10),(1,10),(10,1)],1),
            ([(6,0),(0,6),(15,0),(0,15),(15,6),(6,15),
              (4,7),(7,4),(4,10),(10,4),(7,10),(10,7)],1)]}
    emb=[]
    for k in [1,2,3,4,5,6,7,8,9,21]:
        f,labels,d,h=su3_data(k)
        pos={x:i for i,x in enumerate(labels)}
        n=None
        if k<=9:
            lab,n=su3_fusion(k)
            for j in range(len(labels)):
                assert f.mul(d[pos[(1,0)]],d[j])==f.sum(
                    f.scale(d[t],int(n[pos[(1,0)],j,t]))
                    for t in range(len(labels)) if n[pos[(1,0)],j,t])
        fusion.append({'family':'SU3','level':k,'rank':len(labels),
                       'max_multiplicity':int(n.max()) if n is not None else None,
                       'labels':labels,'twists':[str(x) for x in h],
                       'twist_order':lcm(*(x.denominator for x in h)),
                       'cyclotomic_order':f.order,'dimensions':[f.text(x) for x in d],
                       'fusion_computed':n is not None})
        if n is not None:
            save(f'su3_{k}_fusion.json',{'labels':labels,'fusion':sparse(n)})
        if k in eblocks:
            b=[]
            for block,mult in eblocks[k]:
                assert len({h[pos[x]] for x in block})==1
                for _ in range(mult):
                    b.append([int(x in block) for x in labels])
            b=np.array(b,dtype=np.int64).T
            m=b[:,0].tolist()
            child={3:4,5:6,9:3,21:2}[k]
            rows.append(algebra_record(f'SU3_{k}:conformal',f,d,m,child))
            dimA=f.sum(f.scale(x,int(v)) for x,v in zip(d,m))
            # These children are pointed; each branching column has dim_A.
            for col in b.T:
                assert f.sum(f.scale(x,int(v)) for x,v in zip(d,col))==dimA
            z=b@b.T
            emb.append({'level':k,'child':{3:'Spin(8)_1',5:'SU(6)_1',9:'E6_1',21:'E7_1'}[k],
                        'blocks':[{'labels':block,'column_multiplicity':mult}
                                  for block,mult in eblocks[k]],
                        'rank_local':len(b.T),'rank_modules':int(np.trace(z)),
                        'rank_bimodules':int(np.sum(z*z)),
                        'branching':b.tolist(),'T_checked':True,
                        'branching_dimensions_checked':True,
                        'S_checked':False,'boundary_fusion_computed':False})
    save('wzw.json',fusion)
    save('conformal_embeddings.json',emb)
    save('algebra_dimensions.json',rows)
    return rows


def free_orbit_multiplicities():
    rows=[]
    for k in range(4,81,4):
        n=su2_fusion(k)
        # Even labels below k/2 are local, have trivial stabilizer, and induce
        # simple objects. This deliberately excludes unresolved fixed-point terms.
        labels=list(range(0,k//2,2))
        vals=[(int(n[a,b,c]+n[a,b,k-c]),a,b,c)
              for a,b,c in product(labels,repeat=3)]
        maximum=max(x[0] for x in vals)
        wit=next((a,b,c) for m,a,b,c in vals if m==maximum)
        rows.append({'level':k,'free_local_labels':labels,'max_free_output_coefficient':maximum,
                     'witness':wit,'stabilizers':[1,1,1],
                     'bound':2,'fixed_point_coefficients_computed':False})
    assert next(x for x in rows if x['level']==12)['max_free_output_coefficient']==2
    save('simple_current_channels.json',rows)
    return rows


def d_even_boundary_fusion():
    """Full resolved fusion rings of SU(2)_(4m) modules over 0+(4m).

    The two fixed-point resolutions p,q are interchanged by the dual C2 action.
    Their difference is the Chebyshev character with fundamental eigenvalue 0.
    Rigidity determines the remaining p,q products. Both ring identities and
    the complete induction homomorphism are checked below.
    """
    rows=[]
    for m in range(1,11):
        k=4*m;fixed=2*m;p=fixed;q=fixed+1;r=fixed+2
        parent=su2_fusion(k)
        n=np.zeros((r,r,r),dtype=np.int64)
        b=np.zeros((k+1,r),dtype=np.int64)
        for i in range(k+1):
            if i==fixed:b[i,p]=b[i,q]=1
            else:b[i,min(i,k-i)]=1
        for i,j in product(range(fixed),repeat=2):
            for c in range(fixed):n[i,j,c]=parent[i,j,c]+parent[i,j,k-c]
            n[i,j,p]=n[i,j,q]=parent[i,j,fixed]
        for i in range(fixed):
            for c in range(fixed):
                n[i,p,c]=n[p,i,c]=n[i,q,c]=n[q,i,c]=parent[i,fixed,c]
            if i%2==0:
                a=int(i%4==0);bb=1-a
                n[i,p,p]=n[p,i,p]=n[i,q,q]=n[q,i,q]=a
                n[i,p,q]=n[p,i,q]=n[i,q,p]=n[q,i,p]=bb
        for c in range(0,fixed,2):
            a=int(c%4==0);bb=1-a
            n[p,p,c]=n[q,q,c]=a if m%2==0 else bb
            n[p,q,c]=n[q,p,c]=bb if m%2==0 else a
        if m%2==0:n[p,p,p]=n[q,q,q]=1
        else:n[p,p,q]=n[q,q,p]=1
        audit_fusion(n)
        for i,j in product(range(k+1),repeat=2):
            lhs=np.tensordot(b[i],np.tensordot(b[j],n,axes=(0,1)),axes=(0,0))
            assert np.array_equal(lhs,parent[i,j]@b)
        f,d,h=su2_data(k)
        bd=d[:fixed]+[f.scale(d[fixed],Fraction(1,2))]*2
        for a,c in product(range(r),repeat=2):
            assert f.mul(bd[a],bd[c])==f.sum(f.scale(bd[t],int(n[a,c,t]))
                                           for t in range(r) if n[a,c,t])
        row={'level':k,'rank_boundary':r,'algebra_length':2,
             'parent_max_multiplicity':1,'boundary_max_multiplicity':int(n.max()),
             'full_fusion':sparse(n),'induction':b.tolist(),
             'all_fusion_identities_checked':True,'induction_homomorphism_checked':True,
             'dimension_character_checked':True}
        rows.append(row)
    save('d_even_boundaries.json',rows)
    return rows


def isotropic_subspaces_binary(n):
    """Enumerate actual totally singular subspaces, not a count formula."""
    size=1<<(2*n)
    mask=(1<<n)-1
    def q(v):return ((v&mask)&(v>>n)).bit_count()%2
    bosons=[x for x in range(size) if q(x)==0]
    current={frozenset([0])}
    counts=[1]
    for dim in range(n):
        nxt=set()
        for w in current:
            for v in bosons:
                if v in w:continue
                coset=frozenset(x^v for x in w)
                if all(q(x)==0 for x in coset):
                    nxt.add(w|coset)
        current=nxt;counts.append(len(current))
    return bosons,sorted(current,key=lambda x:tuple(sorted(x))),counts


def pointed_boundaries():
    rows=[]
    for n in range(1,5):
        bosons,lag,counts=isotropic_subspaces_binary(n)
        b=sp.Matrix([[int(v in w) for w in lag] for v in bosons])
        rank=b.rank() if n<=3 else None
        assert len(lag)==prod(2**i+1 for i in range(n))
        row={'toric_layers':n,'bulk_rank':4**n,'boson_count':len(bosons),
             'lagrangian_count':len(lag),'isotropic_subspace_counts':counts,
             'vacuum_vector_rank':rank,'lagrangian_subgroups':[sorted(x) for x in lag]}
        if n<=3:
            gram=b.T*b
            row['boundary_changing_rank_matrix']=[list(map(int,gram.row(i))) for i in range(len(lag))]
            assert gram.rank()==rank
            if rank<len(lag):
                v=b.nullspace()[0]
                den=lcm(*(x.q for x in v))
                row['exact_linear_dependence']=[int(x*den) for x in v]
                assert b*(v*den)==sp.zeros(len(bosons),1)
        # A pointed condensate of order h has dimension and squared norm h.
        row['all_pointed_condensate_deficits']=0
        rows.append(row)
    # Exchange e and m fixes no Lagrangian subgroup in one toric code.
    lags=rows[0]['lagrangian_subgroups']
    swap=lambda x:((x&1)<<1)|((x>>1)&1)
    fixed=[w for w in lags if sorted(swap(x) for x in w)==w]
    assert not fixed
    save('pointed_boundaries.json',rows)
    return rows


def perm_mul(a,b):return tuple(a[b[i]] for i in range(len(a)))


def perm_group(gens):
    ident=tuple(range(len(gens[0])))
    todo=[ident];seen={ident}
    while todo:
        x=todo.pop()
        for g in gens:
            y=perm_mul(x,g)
            if y not in seen:seen.add(y);todo.append(y)
    return sorted(seen)


def group_classes(elements):
    elements=set(elements)
    inverses={x:tuple(x.index(i) for i in range(len(x))) for x in elements}
    classes=[]
    rest=set(elements)
    while rest:
        x=min(rest)
        cls={perm_mul(perm_mul(g,x),inverses[g]) for g in elements}
        central=[g for g in elements if perm_mul(g,x)==perm_mul(x,g)]
        classes.append((x,cls,central));rest-=cls
    return classes


def groups_data():
    fixtures={
        'C2':[(1,0)],
        'C3':[(1,2,0)],
        'S3':[(1,0,2),(1,2,0)],
        'D8':[(1,2,3,0),(0,3,2,1)],
        'A4':[(1,2,0,3),(1,0,3,2)],
        'A5':[(1,2,0,3,4),(1,2,3,4,0)]}
    rows=[]
    for name,gens in fixtures.items():
        elements=perm_group(gens)
        classes=group_classes(elements)
        rank=sum(len(group_classes(z)) for _,_,z in classes)
        row={'group':name,'order':len(elements),'global_dimension_double':len(elements)**2,
             'rank_double':rank,'rank_electric_boundary':len(elements),
             'classes':[{'representative':x,'class_size':len(c),'centralizer_order':len(z),
                         'centralizer_class_count':len(group_classes(z))} for x,c,z in classes]}
        # All transitive subgroup algebras Fun(G/H) have an exact integer gap:
        # index(G:H) minus number of H-double cosets. Enumerate cyclic H here.
        subs={frozenset([tuple(range(len(elements[0])))])}
        for x in elements:subs.add(frozenset(perm_group([x])))
        rec=[]
        for h in sorted(subs,key=lambda s:(len(s),sorted(s))):
            rest=set(elements);double=[]
            while rest:
                g=min(rest)
                dc={perm_mul(perm_mul(a,g),b) for a,b in product(h,repeat=2)}
                double.append(dc);rest-=dc
            index=len(elements)//len(h);norm=len(double)
            assert index>=norm
            rec.append({'subgroup':sorted(h),'index_dim_A':index,'vacuum_norm_squared':norm,
                        'deficit':index-norm})
        row['cyclic_subgroup_algebras']=rec
        rows.append(row)
    assert next(x for x in rows if x['group']=='A5')['rank_double']==22
    # Full D(S3) modular data and exact Verlinde fusion.
    s=sp.Matrix([[1,1,2,3,3,2,2,2],
                 [1,1,2,-3,-3,2,2,2],
                 [2,2,4,0,0,-2,-2,-2],
                 [3,-3,0,3,-3,0,0,0],
                 [3,-3,0,-3,3,0,0,0],
                 [2,2,-2,0,0,4,-2,-2],
                 [2,2,-2,0,0,-2,-2,4],
                 [2,2,-2,0,0,-2,4,-2]])/6
    assert s*s==sp.eye(8)
    n=np.zeros((8,8,8),dtype=np.int64)
    for i,j,k in product(range(8),repeat=3):
        x=sum(s[i,t]*s[j,t]*s[k,t]/s[0,t] for t in range(8))
        assert x.q==1 and x>=0;n[i,j,k]=int(x)
    audit_fusion(n)
    save('double_S3.json',{'labels':['1','sign','standard','t+','t-','c0','c1','c2'],
                          'S_six_times':[[int(x) for x in (6*s).row(i)] for i in range(8)],
                          'twists':['0','0','0','0','1/2','0','1/3','2/3'],
                          'fusion':sparse(n),'max_multiplicity':int(n.max())})
    save('groups.json',rows)
    return rows


def ty_and_ising():
    rows=[]
    for a in range(2,9):
        n=ty_fusion(a)
        f=Cyclotomic(a)
        for sign in [1,-1]:
            # The standard TY associator is tau*chi(x,y)^(-1).
            # Verify its unitarity without adjoining sqrt(a): chi chi*=a I.
            for x,y in product(range(a),repeat=2):
                val=f.sum(f.z((y-x)*j) for j in range(a))
                assert val==f.scalar(a if x==y else 0)
            rows.append({'group':f'C{a}','tau':f'{sign}/sqrt({a})','rank':a+1,
                         'global_dimension':2*a,'fusion':sparse(n),
                         'max_multiplicity':1,'nu2_noninvertible':sign,
                         'Fourier_unitarity_checked':True,
                         'canonical_center_algebra_dimension':2*a,
                         # The induction object in Z(TY) is not assumed multiplicity-free.
                         'center_vacuum_norm_not_computed':True})
    # For the standard Ising modular category the canonical diagonal algebra
    # in Ising x Ising^rev has dimensions 1,1,2 and multiplicities 1,1,1.
    ising={'labels':['1','psi','sigma'],'fusion':sparse(ty_fusion(2)),
           'dimensions':['1','1','sqrt(2)'],'twists':['0','1/2','1/16'],
           'canonical_diagonal_algebra':{'dim_A':4,'vacuum_norm_squared':3,'deficit':1,
                                         'algebra_length':3,'boundary_max_multiplicity':1,
                                         'parent_max_multiplicity':1}}
    save('tambara_yamagami.json',rows)
    save('ising.json',ising)


def other_exact_cards():
    phi=(1+sp.sqrt(5))/2
    # Trace of the Fibonacci B3 commutator from its exact 2x2 F and R matrices:
    # a=phi^-1, b=phi^-1/2, |r1-r2|^2=phi^2.
    trace=sp.simplify(2-phi**(-3)*phi**4)
    assert trace==(3-sp.sqrt(5))/2
    trace_conj=(3+sp.sqrt(5))/2
    assert sp.simplify(trace_conj-2)>0
    # Form the matrices independently in a similarity gauge removing sqrt(phi).
    # All entries then lie in Q(zeta_20).
    cf=Cyclotomic(20)
    ph=cf.add(cf.one,cf.add(cf.z(4),cf.z(-4)))
    iph=cf.inv(ph)
    ff=[[iph,cf.one],[iph,cf.scale(iph,-1)]]
    rr=[[cf.z(-8),cf.zero],[cf.zero,cf.z(6)]]
    ri=[[cf.z(8),cf.zero],[cf.zero,cf.z(-6)]]
    def mm(a,b):
        return [[cf.sum(cf.mul(a[i][t],b[t][j]) for t in range(2))
                 for j in range(2)] for i in range(2)]
    ident=[[cf.one,cf.zero],[cf.zero,cf.one]]
    assert mm(ff,ff)==ident and mm(rr,ri)==ident
    braid2=mm(mm(ff,rr),ff);braid2inv=mm(mm(ff,ri),ff)
    comm=mm(mm(mm(rr,braid2),ri),braid2inv)
    commtrace=cf.add(comm[0][0],comm[1][1])
    commdet=cf.sub(cf.mul(comm[0][0],comm[1][1]),cf.mul(comm[0][1],comm[1][0]))
    assert commtrace==cf.sub(cf.scalar(2),ph) and commdet==cf.one
    symmetry=[]
    # A=1+e in the toric code: algebra automorphisms have f(e)=+/- e.
    # A trivial C2 permutation action with coherence eta(g,g)_e=-1 cannot lift.
    for a in [1,-1]:
        symmetry.append({'algebra_automorphism_on_e':a,'square':a*a,
                         'required_coherence':-1,'equivariant':a*a==-1})
    # Normalized theta, rather than a framing-anomaly scalar, throughout.
    f,d,h=su2_data(4)
    parent_order=lcm(*(x.denominator for x in h))
    child_h=[Fraction(0),Fraction(1,3),Fraction(1,3)]
    child_order=lcm(*(x.denominator for x in child_h))
    assert parent_order==24 and child_order==3
    assert any((3*x)%1 for x in h)
    save('small_exact_cards.json',{
        'Fibonacci_braid_commutator':{'trace':str(trace),'trace_Galois_conjugate':str(trace_conj),
                                    'conjugate_exceeds_2':True,
                                    'matrix_product_checked':True,'cyclotomic_order':20,
                                    'trace_coordinates':cf.coordinates(commtrace),
                                    'determinant':1,
                                    'consequence':'commutator has infinite projective order'},
        'boundary_symmetry_obstruction':symmetry,
        'torus_kernel':{'parent':'SU2_4','child':'SU3_1','parent_twist_order':parent_order,
                       'child_twist_order':child_order,'T_cubed_scalar_in_parent':False,
                       'T_cubed_identity_in_child':True},
        'FS_induction':{'parent':'SU2_4','label':2,'nu2_parent':1,
                        'induction':'a+a^2 in Vec_C3','nu2_induced':0,
                        'reason':'neither a nor a^2 is self-dual'},
        'noncommutative_gap_control':{'category':'Fibonacci','algebra':'End(tau)=1+tau',
                                    'dim_A':str(phi**2),'vacuum_norm_squared':2,
                                    'deficit':str(sp.simplify(phi**2-2)),
                                    'commutative':False}})


def canon_audit():
    manifest=json.loads((ROOT/'inputs/rings/category_l0_canon_v1.json').read_text())
    rows=[]
    for member in manifest['rank_files']:
        path=ROOT/'inputs'/member['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==member['sha256']
        doc=json.loads(path.read_text())
        for ix,ring in enumerate(doc['replay']['rings']):
            r=ring['rank'];n=np.zeros((r,r,r),dtype=np.int64)
            for a,b,c,v in ring['N']:n[int(a)-1,int(b)-1,int(c)-1]=v
            audit_fusion(n,[x-1 for x in ring['dual']])
            rows.append({'rank':r,'index':ix,'M':int(n.max()),'based_ring_checked':True,
                         'category_or_condensate_asserted':False})
    assert len(rows)==115
    save('canon_audit.json',{'count':len(rows),'records':rows,'grade':'RING_ONLY'})


def main():
    jobs=[su2_modular_invariants,ade_boundaries,wzw_data,free_orbit_multiplicities,d_even_boundary_fusion,
          pointed_boundaries,groups_data,ty_and_ising,other_exact_cards,canon_audit]
    for job in jobs:
        print(job.__name__,flush=True);job()
    save('environment.json',{'python':sys.version,'executable':sys.executable,
                            'sympy':sp.__version__,'numpy':np.__version__,
                            'platform':platform.platform(),
                            'arithmetic':'integer matrices, rational numbers, cyclotomic quotient rings',
                            'all_jobs_completed':True})
    print('all exact jobs completed',flush=True)


if __name__=='__main__':main()
