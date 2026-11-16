"""Energy certificates for the 3x4 and 4x4 periodic Fibonacci spin bilayers."""
import argparse
from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
import json
import math
from pathlib import Path
import time

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigsh

from bilayer import MODEL_SHA, ROOT, clean, matrix, periodic_terms, scalar
from certificate import save, sha
from gram import center, load_kernel, propose_factor, verify_factor


@cache
def weight_count(weights, n, down):
    if down < 0 or down > (len(weights)-1)*n:
        return 0
    if n == 0:
        return 1
    return sum(m*weight_count(weights, n-1, down-j) for j,m in enumerate(weights))


def dimensions(lx, ly):
    n = lx*ly
    group = list(product(range(lx),range(ly)))
    orders = [math.lcm(lx//math.gcd(x,lx), ly//math.gcd(y,ly)) for x,y in group]
    report = {}
    for name, weights in [('bilayer',(1,2,2,2,1)), ('layer_A',(1,1,1,1))]:
        down = n*(len(weights)-1)//2
        fixed = [[weight_count(weights,n//d,j//d) if j%d==0 else 0 for d in orders]
                 for j in range(down+1)]
        largest = 0
        reconstructed = 0
        for kx,ky in group:
            phases = [(kx*x*(12//lx)+ky*y*(12//ly))%12 for x,y in group]
            prev = 0
            for j,row in enumerate(fixed):
                trace = [sum(a*int(tab[t]) for a,t in zip(row,phases))
                         for tab in (_COS_R,_COS_S,_SIN_R,_SIN_S)]
                if trace[1:]!=[0,0,0] or trace[0]%(2*n):
                    raise ValueError('noninteger multiplicity')
                m = trace[0]//(2*n)
                mult = m-prev
                if mult<0:
                    raise ValueError('negative total-spin multiplicity')
                largest = max(largest,mult)
                reconstructed += mult*(n*(len(weights)-1)-2*j+1)
                prev = m
        if reconstructed!=sum(weights)**n:
            raise ValueError('total-spin components do not exhaust the physical space')
        report[name] = dict(full=reconstructed,central=weight_count(weights,n,down),
                            largest_momentum=sum(fixed[-1])//n,
                            lowest_spin_zero_momentum=(sum(fixed[-1])-sum(fixed[-2]))//n,
                            largest_total_spin_momentum=largest)
    return report


def instance(lx):
    if lx not in (3,4) or sha(ROOT/'input/model.json') != MODEL_SHA:
        raise ValueError('unrecognized torus or unpinned template')
    model = json.loads((ROOT/'input/model.json').read_bytes())
    if (model['instance'] != dict(shape=[3,3],periodic=[True,True],parameters={'p0':1})
        or json.loads((ROOT/'input/physical_conditions.json').read_bytes()) != {'charges':[]}):
        raise ValueError('unexpected template instance or physical scope')
    model['instance']['shape'] = [lx,4]
    return model


def remap(terms, mapping):
    result = Counter()
    for key, value in terms.items():
        mapped, sign = scalar(tuple(mapping[i] for i in key))
        result[mapped] += sign*value
    return clean(result)


def restrict(terms, support):
    index = {s:j for j,s in enumerate(support)}
    inside = {k:v for k,v in terms.items() if all(i in index for i in k)}
    return remap(inside,index)


def supports(lx):
    return [tuple((x+dx)%lx+lx*y for dx in (0,1) for y in range(4)) for x in range(lx)]


def lower_supports(lx, patch):
    if patch=='2x4':
        return supports(lx)
    if patch=='3x3' and lx==3:
        return [tuple(x+3*((y+j)%4) for j in range(3) for x in range(3)) for y in range(4)]
    raise ValueError('unsupported A-layer cluster')


def layer_split(lx, alpha, patch='2x4'):
    if alpha <= 0:
        raise ValueError('square coefficient must be positive')
    h = periodic_terms(instance(lx))
    bare = [{tuple(i//2 for i in k):v for k,v in h.items() if all(i%2==l for i in k)}
            for l in (0,1)]
    corrected = [Counter(terms) for terms in bare]
    mixed = {k:v for k,v in h.items() if len({i%2 for i in k})==2}
    cross = Counter()
    offset = F(0)
    for x,y in product(range(lx),range(4)):
        corners = [(x+dx)%lx+lx*((y+dy)%4) for dx,dy in ((0,0),(1,0),(1,1),(0,1))]
        for i,j in product(corners,repeat=2):
            cross[tuple(sorted((2*i,2*j+1)))] += F(1,16)
        for l,(g,s) in enumerate(((alpha,F(3,2)),(1/(1024*alpha),F(1,2)))):
            for i,j in combinations(corners,2):
                corrected[l][tuple(sorted((i,j)))] -= 2*g
            offset -= 4*g*s*(s+1)
    if cross != mixed:
        raise ValueError('plaquette squares do not reconstruct all interlayer terms')

    strips = lower_supports(lx,patch)
    a = clean(corrected[0])
    counts = {k:sum(all(i in support for i in k) for support in strips) for k in a}
    local = restrict({k:v/counts[k] for k,v in a.items()},strips[0])
    rebuilt = Counter()
    for support in strips:
        rebuilt.update(remap(local,support))
    if clean(rebuilt) != a:
        raise ValueError('A strips fail to recompose the full corrected layer')
    # Positivity on the odd/even spin weight nearest zero covers every SU(2) irrep.
    return bare, (local, clean(corrected[1])), offset, len(h)


# 2 cos(t*pi/6), 2 sin(t*pi/6) in the basis (1,sqrt(3)).
_COS_R = np.array([2,0,1,0,-1,0,-2,0,-1,0,1,0])
_COS_S = np.array([0,1,0,0,0,-1,0,-1,0,0,0,1])
_SIN_R = np.roll(_COS_R,3)
_SIN_S = np.roll(_COS_S,3)


def momentum_blocks(act, nx, ny, site_maps):
    group = list(product(range(nx),range(ny)))
    strides = np.array([math.prod(act.dims[i+1:]) for i in range(len(act.dims))])
    digits = act.states[:,None]//strides%np.array(act.dims)
    perm = []
    for dst in site_maps:
        moved = digits @ strides[dst]
        p = np.searchsorted(act.states,moved)
        if not np.array_equal(act.states[p],moved):
            raise ValueError('translation leaves the selected magnetic space')
        perm.append(p)
    perm = np.array(perm)
    if not np.array_equal(perm[0],np.arange(len(digits))):
        raise ValueError('incorrect identity action')
    for a,(x,y) in enumerate(group):
        for b,(u,v) in enumerate(group):
            c = ((x+u)%nx)*ny+(y+v)%ny
            if not np.array_equal(perm[a,perm[b]],perm[c]):
                raise ValueError('incorrect translation group law')
    generators = ([ny] if nx>1 else [])+([1] if ny>1 else [])
    for p in perm[generators]:
        if (act.kr[p][:,p]-act.kr).nnz or (act.ki[p][:,p]-act.ki).nnz:
            raise ValueError('inexact translation symmetry')
    reps = np.flatnonzero(perm.min(axis=0)==np.arange(len(digits)))
    orbit = np.empty(len(digits),int)
    shift = np.empty(len(digits),int)
    sizes = []
    for o,s in enumerate(reps):
        members, who = np.unique(perm[:,s],return_index=True)
        orbit[members],shift[members] = o,who
        sizes.append(len(members))
    sizes = np.array(sizes)
    gs = [op.multiply(act.norm[:,None]).tocoo() for op in (act.kr,act.ki)]
    covered = 0
    for kx,ky in group:
        phase = np.array([(kx*x*(12//nx)+ky*y*(12//ny))%12 for x,y in group])
        keep = ~np.any((perm[:,reps]==reps)&(phase[:,None]!=0),axis=0)
        m = int(keep.sum())
        by_orbit = np.full(len(reps),-1)
        by_orbit[keep] = np.arange(m)
        idx, angle = by_orbit[orbit], phase[shift]
        pieces = []
        for g in gs:
            use = (idx[g.row]>=0)&(idx[g.col]>=0)
            rows,cols = g.row[use],g.col[use]
            delta = (angle[cols]-angle[rows])%12
            ij = (idx[rows],idx[cols])
            pieces.append([coo_matrix((g.data[use]*table[delta],ij),shape=(m,m)).tocsr()
                           for table in (_COS_R,_COS_S,_SIN_R,_SIN_S)])
        r,i = pieces
        parts = (r[0]-i[2],r[1]-i[3],i[0]+r[2],i[1]+r[3])
        covered += m
        yield f'{kx}{ky}',parts,2*act.scale,act.norm[reps[keep]]*sizes[keep]
    if covered != len(digits):
        raise ValueError('incomplete momentum decomposition')


def component(lx, layer, terms, patch='2x4'):
    if layer=='A':
        if patch=='3x3' and lx==3:
            act = matrix((4,)*9,terms)
            maps = [[3*(j//3)+(j%3+t)%3 for j in range(9)] for t in range(3)]
            return act,(3,1,maps)
        act = matrix((4,)*8,terms)
        maps = [[4*(j//4)+(j%4+t)%4 for j in range(8)] for t in range(4)]
        return act,(1,4,maps)
    act = matrix((2,)*(4*lx),terms)
    maps = [[(j%lx+x)%lx+lx*((j//lx+y)%4) for j in range(4*lx)]
            for x,y in product(range(lx),range(4))]
    return act,(lx,4,maps)


def product_trial(lx, bare):
    # Each piece is twirled over SU(2) independently. Every omitted pair or
    # triangle has a one-spin factor with zero mean on one of these pieces.
    strips = supports(lx)
    a = [strips[x] for x in range(0,lx-1,2)]
    if lx%2:
        a.append(tuple(lx-1+lx*y for y in range(4)))
    pieces = [(0,s) for s in a]+[(1,tuple(range(4*lx)))]
    by_site = {2*i+l:p for p,(l,s) in enumerate(pieces) for i in s}
    h = periodic_terms(instance(lx))
    if len(by_site)!=8*lx or any(len(set(k))!=len(k) for k in h):
        raise ValueError('invalid trial partition or repeated spin in a scalar term')
    for k in h:
        counts = Counter(by_site[i] for i in k)
        if len(counts)>1 and 1 not in counts.values():
            raise ValueError('a crossing product has no zero one-spin factor')
    for p,(l,s) in enumerate(pieces):
        if l==0 and p==1 and lx==4:
            # Both disjoint A strips are translations of the same trial.
            if restrict(bare[l],s)!=restrict(bare[l],a[0]):
                raise ValueError('trial strips differ')
            continue
        copies = 2 if lx==4 and l==0 else 1
        yield f'{"B" if l else "A"}{len(s)}',matrix(((2 if l else 4),)*len(s),restrict(bare[l],s)),copies


def integer_trial(act):
    h = act.numeric()
    v0 = np.random.default_rng(3551).standard_normal(h.shape[0])
    _,v = eigsh(h,k=1,which='SA',v0=v0,tol=1e-10)
    v = v[:,0]/np.sqrt(act.norm)
    v *= (1<<20)/np.max(abs(v))
    return np.rint(np.column_stack((v.real,v.imag))).astype(np.int32)


def rayleigh(act,q):
    if q.dtype!=np.int32 or q.shape!=(len(act.norm),2):
        raise ValueError('wrong trial witness')
    r,i = q[:,0].astype(np.int64),q[:,1].astype(np.int64)
    row_norm = max(np.asarray((abs(act.kr)+abs(act.ki)).sum(axis=1)).ravel())
    if int(np.max(np.abs(q.astype(np.int64))))*int(row_norm) >= 2**62:
        raise ValueError('unsafe integer sparse product')
    hr,hi = act.kr @ r-act.ki @ i,act.kr @ i+act.ki @ r
    den,num = 0,0
    for a,b,c,d,w in zip(r,i,hr,hi,act.norm):
        den += (int(a)**2+int(b)**2)*int(w)
        num += (int(a)*int(c)+int(b)*int(d))*int(w)
    return F(num,den*act.scale)


def run(lx,folder,library,build,alpha=None,patch='2x4'):
    start = time.monotonic()
    conditions = ROOT/'input/physical_conditions.json'
    findings = {}
    if build:
        folder.mkdir(exist_ok=False)
        save(folder/'model.json',instance(lx))
        problem = dict(template=MODEL_SHA,model=sha(folder/'model.json'),
             conditions=sha(conditions),energy='total/J_ref',scope='global-ground-energy',
             shape=[lx,4],alpha=str(alpha))
        if patch!='2x4':
            problem['A_patch'] = patch
        save(folder/'problem.json',problem)
    problem = json.loads((folder/'problem.json').read_bytes())
    alpha = F(problem['alpha'])
    patch = problem.get('A_patch','2x4')
    expected = dict(template=MODEL_SHA,model=sha(folder/'model.json'),conditions=sha(conditions),
                    energy='total/J_ref',scope='global-ground-energy',shape=[lx,4],alpha=str(alpha))
    if patch!='2x4':
        expected['A_patch'] = patch
    if (problem!=expected
        or json.loads((folder/'model.json').read_bytes()) != instance(lx)):
        raise ValueError('problem does not match independent model and scope')
    key = sha(folder/'problem.json')
    cert = ({'problem':key,'lower':{},'upper':{}} if build
            else json.loads((folder/'certificate.json').read_bytes()))
    if cert['problem']!=key:
        raise ValueError('certificate binding mismatch')
    bare,corrected,offset,term_count = layer_split(lx,alpha,patch)
    lower,upper = offset,F(0)
    for layer,terms,copies in zip(('A','B'),corrected,(len(lower_supports(lx,patch)),1)):
        act,group = component(lx,layer,terms,patch)
        if build:
            trial = F(math.floor(float(center(act))*10**7)-4,10**7)
            cert['lower'][layer] = dict(trial=str(trial),bits=27,factors={})
        record = cert['lower'][layer]
        trial,bits = F(record['trial']),record['bits']
        if bits!=27:
            raise ValueError('unsupported witness precision')
        values = []
        blocks = {}
        for k,parts,den,w in momentum_blocks(act,*group):
            print(f'  {layer} momentum {k}, dimension {len(w)}',flush=True)
            path = folder/f'{layer}-{k}.npz'
            if build:
                np.savez_compressed(path,q=propose_factor(parts,den,w,trial,bits))
                record['factors'][k] = sha(path)
            if sha(path)!=record['factors'][k]:
                raise ValueError('changed factor')
            with np.load(path,allow_pickle=False) as data:
                e,details = verify_factor(parts,den,w,trial,bits,library,data['q'])
            values.append(e)
            blocks[k] = details
        if set(record['factors'])!=set(blocks):
            raise ValueError('incorrect set of block witnesses')
        findings[layer] = dict(copies=copies,bound=str(min(values)),blocks=blocks)
        lower += copies*min(values)
        print(f'{lx}x4 {layer}: {len(blocks)} blocks verified, local lower {float(min(values)):.10f}',flush=True)
    bounds = {}
    for tag,act,copies in product_trial(lx,bare):
        path = folder/f'trial-{tag}.npy'
        if build:
            np.save(path,integer_trial(act))
            cert['upper'][tag] = sha(path)
        if sha(path)!=cert['upper'][tag]:
            raise ValueError('changed product trial vector')
        bound = rayleigh(act,np.load(path,allow_pickle=False))
        bounds[tag] = dict(copies=copies,energy=str(bound))
        upper += copies*bound
    if lower>upper:
        raise ValueError('inverted physical energy interval')
    if build:
        save(folder/'certificate.json',cert)
    receipt = dict(problem=key,certificate=sha(folder/'certificate.json'),shape=[lx,4],
                   scope='global-ground-energy',units='total/J_ref',physical_scalar_terms=term_count,
                   alpha=str(alpha),constant=str(offset),lower=str(lower),upper=str(upper),
                   lower_components=findings,upper_components=bounds,dimensions=dimensions(lx,4),
                   transfer_spectrum={str(v):m for v,m in Counter(
                       a*b for a,b in product(
                           ((1,F(1,4),F(1,4)) if lx==3 else (1,F(1,2),0,F(1,2))),
                           (1,F(1,2),0,F(1,2)))).items()})
    if build:
        save(folder/'construction.json',receipt)
    else:
        if json.loads((folder/'construction.json').read_bytes())!=receipt:
            raise ValueError('independent replay disagrees with construction')
        save(folder/'receipt.json',receipt)
    print(f'{lx}x4 [{float(lower):.10f}, {float(upper):.10f}], {time.monotonic()-start:.2f}s',flush=True)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('build','verify'))
    p.add_argument('lx',type=int,choices=(3,4))
    p.add_argument('directory',type=Path)
    p.add_argument('kernel',type=Path)
    p.add_argument('--alpha',type=F,default=F(33,1024))
    p.add_argument('--patch',choices=('2x4','3x3'),default='2x4')
    args = p.parse_args()
    run(args.lx,args.directory,load_kernel(args.kernel),args.mode=='build',args.alpha,args.patch)
