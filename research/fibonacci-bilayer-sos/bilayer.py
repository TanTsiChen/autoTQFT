"""Exact term and translated-cluster accounting for the pinned 3x3 spin bilayer."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import permutations, product
import json
import math
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix, csr_matrix, diags

ROOT = Path(__file__).resolve().parent
MODEL_SHA = '7830f41caddc81d02c7a04516e739e525ec387e6b9a02e334f63984de943ed97'

def number(x):
    if type(x) is int:
        return F(x)
    if set(x) == {'rational'}:
        return F(*x['rational'])
    if set(x) == {'multiply'}:
        return math.prod(map(number, x['multiply']))
    if x == {'parameter': 'p0'}:
        return F(1)
    raise ValueError(x)

def scalar(sites):
    """Exchange has two sites. Chirality has three, in antisymmetric order."""
    if len(set(sites)) != len(sites):
        raise ValueError('a lifted term collapses onto one physical spin')
    inversions=sum(a>b for j,a in enumerate(sites) for b in sites[j+1:])
    return tuple(sorted(sites)), (-1)**inversions if len(sites)==3 else 1

def site(x, y, layer):
    return 2*(x%3+3*(y%3)) + layer

def transform(i, t=(0, 0), rotate=0):
    y,x = divmod(i//2, 3)
    for _ in range(rotate):
        x,y = -y,x
    return site(x+t[0], y+t[1], i%2)

def clean(c):
    return {k:v for k,v in c.items() if v}

def moved(terms, t=(0, 0), rotate=0):
    out=Counter()
    for sites,c in terms.items():
        key,sign=scalar(tuple(transform(i,t,rotate) for i in sites))
        out[key]+=sign*c
    return clean(out)

def components(k):
    if k==2:
        return [(('o'+str(i),)*2, 1) for i in (2,3,4)]
    return [(tuple('o'+str(i) for i in order), scalar(order)[1])
            for order in permutations((2,3,4))]

@lru_cache
def physical():
    source=(ROOT/'input/model.json').read_bytes()
    model=json.loads(source)
    if sha256(source).hexdigest()!=MODEL_SHA:
        raise ValueError('model bytes differ from the selected git blob')
    if (model['instance']!=dict(shape=[3,3],periodic=[True,True],parameters={'p0':1})
            or json.loads((ROOT/'input/physical_conditions.json').read_bytes())!={'charges':[]}
            or model['reference_order']!={'axes':[1,0],'basis':['b0','b1']}):
        raise ValueError('unsupported physical input')
    terms=periodic_terms(model)
    if any(moved(terms,t)!=terms for t in [(1,0),(0,1)]) or moved(terms,rotate=1)!=terms:
        raise ValueError('inexact spatial symmetry')
    return terms

def periodic_terms(model):
    """Fold the pinned Cartesian templates on the periodic instance's own shape."""
    lx,ly=model['instance']['shape']
    cart=Counter()
    for term in model['terms']:
        if term.get('hc',False):
            raise ValueError('unexpected generated adjoint')
        for p in model['domains'][term['domain']]['patterns']:
            for x,y in product(range(lx),range(ly)):
                entries=[]
                for h,op,slot in term['operators']:
                    mem=p['members'][slot]
                    b=mem['basis']
                    if model['assignment'][b]!=h:
                        raise ValueError('wrong operator species')
                    dx,dy=mem['offset']
                    i=2*((x+dx)%lx+lx*((y+dy)%ly))+int(b[1])
                    entries.append((i,op))
                cart[tuple(sorted(entries))]+=number(term['coefficient'])
    terms={}
    recomposed=Counter()
    for key in sorted({tuple(i for i,_ in m) for m in cart}):
        comp=components(len(key))
        c=cart[tuple(zip(key,comp[0][0]))]
        if c:
            terms[key]=c
        for operators,sign in comp:
            recomposed[tuple(zip(key,operators))]+=sign*c
    if clean(cart)!=clean(recomposed):
        raise ValueError('Cartesian and spin-scalar term maps differ')
    return terms

def cluster(support, target, translations=True):
    """Distribute each coefficient over all translated copies containing it."""
    support=tuple(sorted(support))
    shifts=list(product(range(3),repeat=2)) if translations else [(0,0)]
    local={k:c for k,c in target.items() if set(k)<=set(support)}
    counts=Counter()
    rebuilt=Counter()
    for t in shifts:
        for k in local:
            key,_=scalar(tuple(transform(i,t) for i in k))
            counts[key]+=1
    local={k:c/counts[k] for k,c in local.items()}
    for t in shifts:
        rebuilt.update(moved(local,t))
    if clean(rebuilt)!=clean(target):
        raise ValueError('translated clusters fail to reconstruct the target')
    lookup={i:j for j,i in enumerate(support)}
    return tuple(2 if i%2 else 4 for i in support), {tuple(lookup[i] for i in k):c for k,c in local.items()}, len(shifts)

def partition(kind, weight=F(0)):
    h=physical()
    if kind in ('plaquette','strip','mixed'):
        shapes={'plaquette':[(2,2)],'strip':[(3,3)],'mixed':[(3,2),(2,3)]}[kind]
        parts=[]
        for widths in shapes:
            support=[site(x,y,l) for l,n in enumerate(widths)
                     for x,y in product(range(n),range(2))]
            parts.append(cluster(support,{k:v/len(shapes) for k,v in h.items()}))
        return parts,F(0)
    if kind=='completed-squares':
        if weight<=0:
            raise ValueError('square completion requires a positive weight')
        parts=[]
        shift=F(0)
        for l,a in ((0,weight),(1,1/(1024*weight))):
            s=F(3,2) if l==0 else F(1,2)
            target=Counter({k:c for k,c in h.items() if all(i%2==l for i in k)})
            for x,y in product(range(3),repeat=2):
                corners=[site(x+dx,y+dy,l) for dx,dy in ((0,0),(1,0),(1,1),(0,1))]
                for j,i in enumerate(corners):
                    for k in corners[j+1:]:
                        target[tuple(sorted((i,k)))]-=2*a
                shift-=4*a*s*(s+1)
            parts.append(cluster(range(l,18,2),clean(target),False))
        return parts,shift
    raise ValueError(kind)

@dataclass
class Action:
    # H in an unnormalized basis. Physical H = sqrt(D) K invsqrt(D).
    kr: csr_matrix
    ki: csr_matrix
    norm: np.ndarray
    scale: int
    states: np.ndarray
    dims: tuple

    def numeric(self):
        d=np.sqrt(self.norm)
        return ((diags(d) @ (self.kr+1j*self.ki) @ diags(1/d))/self.scale).tocsr()

def matrix(dims, terms, twice_m=None):
    max_down=sum(d-1 for d in dims)
    if twice_m is None:
        twice_m=max_down%2
    if (max_down-twice_m)%2:
        raise ValueError('invalid magnetic weight')
    down=(max_down-twice_m)//2
    strides=np.array([math.prod(dims[i+1:]) for i in range(len(dims))])
    states=np.arange(math.prod(dims))
    digits=(states[:,None]//strides)%np.array(dims)
    select=digits.sum(axis=1)==down
    states=states[select]
    digits=digits[select].astype(np.int64)
    norms=np.prod(np.column_stack([[math.comb(d-1,j) for j in col]
                                  for d,col in zip(dims,digits.T)]),axis=1)
    n=len(states)
    scale=4*math.lcm(*(v.denominator for v in terms.values()))
    rows,cols,real,imag=[],[],[],[]
    def add(r,c,re,im):
        rows.append(r)
        cols.append(c)
        real.append(re)
        imag.append(im)
    index=np.arange(n)
    diag=np.zeros(n,dtype=np.int64)
    for sites,coef in terms.items():
        if len(sites)==4: continue
        u=int(coef*scale/4)
        if len(sites)==2:
            i,j=sites
            diag+=u*(dims[i]-1-2*digits[:,i])*(dims[j]-1-2*digits[:,j])
            pairs=[(i,j,None)]
        else:
            i,j,k=sites
            pairs=[(i,j,k),(j,k,i),(k,i,j)]
        for i,j,k in pairs:
            for left,right,sign in ((i,j,1),(j,i,-1)):
                # J+ e_b=(d-b)e_(b-1), J- e_b=(b+1)e_(b+1).
                mask=(digits[:,left]>0)&(digits[:,right]<dims[right]-1)
                src=index[mask]
                amp=u*(dims[left]-digits[src,left])*(digits[src,right]+1)
                dest=np.searchsorted(states,states[src]-strides[left]+strides[right])
                zeros=np.zeros_like(amp)
                if k is None:
                    add(dest,src,2*amp,zeros)
                else:
                    add(dest,src,zeros,sign*amp*(dims[k]-1-2*digits[src,k]))
    add(index,index,diag,np.zeros_like(diag))
    rc=(np.concatenate(rows),np.concatenate(cols))
    def sparse(vals):
        a=coo_matrix((np.concatenate(vals),rc),shape=(n,n)).tocsr()
        a.eliminate_zeros()
        return a
    kr,ki=sparse(real),sparse(imag)
    four=[k for k in terms if len(k)==4]
    if four:
        # Each four-spin term is the product of two commuting disjoint pair
        # exchanges. Their integral-basis actions at unit coefficient have scale 4.
        # Rebase all terms to denominator 16 times the common coefficient multiple.
        kr=kr*4;ki=ki*4;scale*=4
        pairs={}
        for i,j,k,l in four:
            a,b=(i,j),(k,l)
            if len({i,j,k,l})!=4: raise ValueError('pair factors must be disjoint')
            for key in (a,b):
                if key not in pairs:
                    act=matrix(dims,{key:F(1)},twice_m)
                    if act.scale!=4 or act.ki.nnz: raise ValueError('unexpected pair action')
                    pairs[key]=act.kr
            coef=terms[(i,j,k,l)]*scale/16
            if coef.denominator!=1: raise ValueError('noninteger product-action coefficient')
            kr=kr+(pairs[a] @ pairs[b])*int(coef)
        kr.eliminate_zeros()
    gramr=kr.multiply(norms[:,None]).tocsr()
    grami=ki.multiply(norms[:,None]).tocsr()
    if (gramr-gramr.T).nnz or (grami+grami.T).nnz:
        raise ValueError('exact Hermiticity failed')
    return Action(kr,ki,norms,scale,states,tuple(dims))
