"""Matrix-valued adjacent-row consistency. Produce exact upper witnesses for its SOS optimum."""
import argparse
from collections import Counter
from itertools import product
from fractions import Fraction as F
import json
from pathlib import Path
import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse.linalg import eigsh
from bilayer import MODEL_SHA, clean, cluster, matrix, moved, scalar
from certificate import save,sha
from ceiling import combine,integer_state,prepare,rq
from overlap import conjugate_rows
from rotated import split
from row_check import check_strip_trial


def glide_maps(act):
    groups=[]
    for shift in range(3):
        generator,translation=conjugate_rows(act.states,shift)
        ident=np.arange(len(act.states))
        p=ident
        trans_powers=[]
        for _ in range(3):
            trans_powers.append(p);p=translation[p]
        if not np.array_equal(p,ident): raise ValueError('incorrect translation order')
        if not np.array_equal(generator[translation],translation[generator]):
            raise ValueError('glide does not commute with row translation')
        if not np.array_equal(generator[generator],trans_powers[shift]):
            raise ValueError('square of glide does not translate both rows')
        group=trans_powers+[generator[q] for q in trans_powers]
        if any(not np.array_equal(act.norm[p],act.norm) for p in group):
            raise ValueError('an orbit member changes the product metric')
        groups.append(group)
    return groups


def layer_strip_operators():
    # Translate the oriented strip on the torus before separating the two layers.
    # The physical labels on its six rungs are 0,...,11 in the input convention.
    actions=[]
    for i in range(9):
        g=[F(int(i==j+1)) for j in range(8)]
        local=split(g)[0][2][1]
        full=Counter()
        for t in product(range(3),repeat=2):
            full.update(moved(local,t))
        cross={k:v for k,v in full.items() if v and len({j%2 for j in k})==2}
        if sum(cross.values())!=9 or any(len(k)!=2 for k in cross):
            raise ValueError('cross term incompatible with the polarized product')
        layers=[]
        for l in (0,1):
            terms={k:v for k,v in full.items() if all(j%2==l for j in k) and v}
            d,h,_=cluster(range(l,18,2),terms,False)
            layers.append(matrix(d,h))
        actions.append(layers)
    return actions


def separate_strip_operators():
    actions=[]
    for i in range(9):
        g=[F(int(i==j+1)) for j in range(8)]
        local=split(g)[0][2][1]
        row=[]
        for l,d in enumerate((4,2)):
            terms={tuple(j//2 for j in k):c for k,c in local.items() if all(j%2==l for j in k)}
            row.append(matrix((d,)*6,terms))
        actions.append(row)
    groups=[]
    for a in actions[0]:
        d=a.dims[0];n=d**3
        aa,bb=np.divmod(a.states,n)
        def move(i):
            return (i%d**2)*d+i//d**2
        def indices(left,right):
            dest=left*n+right
            p=np.searchsorted(a.states,dest)
            if not np.array_equal(a.states[p],dest) or not np.array_equal(a.norm[p],a.norm):
                raise ValueError('layer permutation does not preserve the selected metric')
            return p
        trans=indices(move(aa),move(bb))
        gs=[]
        for m in range(3):
            row=bb.copy()
            for _ in range(m): row=move(row)
            ex=indices(row,aa)
            if not np.array_equal(ex[ex],(np.arange(len(trans)),trans,trans[trans])[m]):
                raise ValueError('wrong single-layer glide')
            gs.append(ex)
        for basis in actions:
            op=basis[len(groups)]
            if (op.kr[trans][:,trans]-op.kr).nnz or (op.ki[trans][:,trans]-op.ki).nnz:
                raise ValueError('single-layer strip is not translation invariant')
        groups.append(gs)
    return actions,groups


def four_row_B_operators():
    # A strip cut from a translation-averaged auxiliary four-row B layer has
    # identical end marginals. Only its two-row reduced state enters the SDP.
    matrices=[]
    for i in range(9):
        g=[F(int(i==j+1)) for j in range(8)]
        local=split(g)[0][2][1]
        terms={tuple(j//2 for j in k):c for k,c in local.items() if all(j%2 for j in k)}
        torus=Counter()
        for x,y in product(range(3),range(4)):
            def xy(site):
                return 3*((y+site//3)%4)+(x+site%3)%3
            for k,z in terms.items():
                key,sign=scalar(tuple(xy(j) for j in k))
                torus[key]+=F(3,4)*z*sign
        matrices.append([matrix((2,)*12,clean(torus))])
    return matrices


def separate_kinds(kind):
    if len(kind)==8 and kind.startswith('split-') and kind[-2] in 't012' and kind[-1] in 'tc012':
        return kind[-2:]
    return None


def trial_line(acts,top,small,cover,states,kind,groups,small_groups):
    vals=[]
    separate=separate_kinds(kind)
    for row,tr,sr,cr in zip(acts,top,small,cover):
        en=rq(row[0],states[0])+rq(row[1],states[1])
        if separate:
            for l,k in enumerate(separate):
                v=states[2+l]
                if k=='t': en+=rq(tr[l],v)
                elif k=='c': en+=rq(cr[0],v)
                else:
                    perm=small_groups[l][int(k)]
                    en+=F(9,2)*(rq(sr[l],v)+rq(sr[l],v[perm]))
            if separate=='tt': en-=F(1,36)
        else:
            g=groups[int(kind)][3]
            en+=F(9,2)*(rq(row[2],states[2])+rq(row[2],states[2][g]))
        vals.append(en)
    return [vals[0],*(j-vals[0] for j in vals[1:])]


def basis_operators(acts):
    hs=[[a.numeric() for a in row] for row in acts]
    return [[hs[0][j],*(hs[k][j]-hs[0][j] for k in range(1,9))] for j in range(len(hs[0]))]


def prepare_operators():
    acts=prepare('rotation-strips')
    groups=glide_maps(acts[0][2])
    ops=basis_operators(acts)
    twirled=[]
    for group in groups:
        p=group[3]
        twirled.append([((g+g[p][:,p])*.5).tocsr() for g in ops[2]])
    trans=groups[0][1]
    for row in acts:
        a=row[2]
        if (a.kr[trans][:,trans]-a.kr).nnz or (a.ki[trans][:,trans]-a.ki).nnz:
            raise ValueError('some strip observable is not invariant under translation')
    return acts,groups,ops,twirled


def low_state(x,actions,start,act):
    h=actions[0]+sum(float(u)*curr for u,curr in zip(x,actions[1:]) if u and curr.nnz)
    if h.nnz and np.max(np.abs(h.data))>1e-11:
        _,v=eigsh(h,k=1,which='SA',v0=start,tol=2e-9)
        v=v[:,0]
    else:
        v=start
    coord=integer_state(act,v)
    v=(coord[:,0]+1j*coord[:,1])*np.sqrt(act.norm)
    v/=np.linalg.norm(v)
    return np.array([np.vdot(v,m @ v).real for m in actions]),coord


def sample(x,acts,ops,twirled,top,top_ops,small,small_ops,cover,cover_ops,starts):
    common=[low_state(x,ops[j],starts[j],acts[0][j]) for j in (0,1)]
    choices=[]
    for i,actions in enumerate(twirled):
        line,coord=low_state(x,actions,starts[2],acts[0][2])
        choices.append((9*line,[coord],str(i)))
    layer_options=[]
    for l in (0,1):
        line,coord=low_state(x,top_ops[l],starts[l],top[0][l])
        options=[(line,coord,'t')]
        for k,actions in enumerate(small_ops[l]):
            line,coord=low_state(x,actions,starts[3+l],small[0][l])
            options.append((9*line,coord,str(k)))
        if l==1:
            line,coord=low_state(x,cover_ops,starts[5],cover[0][0])
            options.append((line,coord,'c'))
        layer_options.append(options)
    for a,b in product(*layer_options):
        line=a[0]+b[0]
        if a[2]==b[2]=='t': line[0]-=1/36
        choices.append((line,[a[1],b[1]],'split-'+a[2]+b[2]))
    line,coords,kind=min(choices,key=lambda v:v[0][0]+x @ v[0][1:])
    return line+common[0][0]+common[1][0],[s[1] for s in common]+coords,kind


def state_names(kind):
    if separate_kinds(kind):
        return ('A','B','strip_A','strip_B')
    if kind in ('0','1','2'):
        return ('A','B','T')
    raise ValueError('unrecognized strip trial')


def construct(folder,cap=-29.6,iterations=140):
    start=time.monotonic();folder.mkdir(parents=True,exist_ok=False)
    acts,groups,ops,twirled=prepare_operators()
    top=layer_strip_operators();top_ops=basis_operators(top)
    small,sg=separate_strip_operators()
    small_ops=[[[((g+g[p][:,p])*.5).tocsr() for g in actions] for p in group]
               for group,actions in zip(sg,basis_operators(small))]
    cover=four_row_B_operators();cover_ops=basis_operators(cover)[0]
    seed=np.array([.04793,.04731,.01955,.31143,.15867,.01837,.12508,.04069])
    rng=np.random.default_rng(825);starts=[rng.normal(size=g[0].shape[0]) for g in ops]+[rng.normal(size=len(g.states)) for g in small[0]]+[rng.normal(size=len(cover[0][0].states))]
    x=seed.copy();rows=[];states=[];shifts=[]
    for it in range(iterations):
        line,st,glide=sample(x,acts,ops,twirled,top,top_ops,small,small_ops,cover,cover_ops,starts)
        rows.append(line);states.append(st);shifts.append(glide)
        a=np.array(rows);A=a[:,1:];b=a[:,0];ax=np.c_[-A,np.ones(len(A))]
        dual=linprog(b,A_eq=np.vstack([np.ones(len(a)),A.T]),b_eq=[1]+[0]*8,method='highs')
        print(it,'value',line[0]+np.dot(x,line[1:]),'kind',glide,'upper',dual.fun if dual.success else None,'weights',x.tolist(),flush=True)
        if dual.success and dual.fun<cap:
            active=np.flatnonzero(dual.x>1e-10)
            if len(active)==9:
                affine=[trial_line(acts,top,small,cover,states[j],shifts[j],groups,sg) for j in active]
                try: weights,U=combine(affine)
                except ValueError: pass
                else:
                    cuts=[]
                    for j,w in zip(active,weights):
                        name=f'cut-{j:03}.npz'
                        np.savez_compressed(folder/name,**dict(zip(state_names(shifts[j]),states[j])))
                        cuts.append(dict(file=name,sha256=sha(folder/name),kind=shifts[j],weight=str(w)))
                    save(folder/'overlap_ceiling.json',dict(schema='adjacent-row-consistent-ceiling-v2',
                        model=MODEL_SHA,cuts=cuts,ceiling=str(U),decimal=float(U),
                        row_dimension=512,geometry='3x2 translate-sharing-one-row, both orientations',
                        seconds=time.monotonic()-start))
                    print('CERTIFIED ROW-CONSISTENT CEILING',float(U),flush=True);return
        if dual.success:
            # Solve the unrestricted dual master with its correct sign.
            # c_i + a_i.g >= t, so g = -y_slope.
            x=-dual.eqlin.marginals[1:]
            if np.max(abs(x))>4:
                x=np.clip(x,-4,4)
            if it%4==0:
                master=linprog([0.]*8+[-1.],A_ub=ax,b_ub=b,
                      bounds=[(-1.,1.)]*8+[(None,None)],method='highs')
                if master.success: x=master.x[:8]
        else:
            sep=linprog([0.]*8+[-1.],A_ub=ax,b_ub=np.zeros(len(A)),
                        bounds=[(-1.,1.)]*8+[(None,None)],method='highs')
            if it>=8 and sep.success and sep.x[-1]>1e-9:
                x=seed+2.0*sep.x[:8]
            else:
                master=linprog([0.]*8+[-1.],A_ub=ax,b_ub=b,
                         bounds=[(-.6,.8)]*8+[(None,None)],method='highs')
                x=master.x[:8]
    raise RuntimeError('no sufficient exact upper certificate in this construction')


def replay(folder):
    start=time.monotonic(); data=json.loads((folder/'overlap_ceiling.json').read_bytes())
    if data['schema']!='adjacent-row-consistent-ceiling-v2' or data['model']!=MODEL_SHA or len(data['cuts'])!=9 or data['row_dimension']!=512:
        raise ValueError('invalid overlap ceiling')
    acts,groups,_,_=prepare_operators()
    top=layer_strip_operators()
    small,sg=separate_strip_operators()
    cover=four_row_B_operators()
    rows=[];seen=set()
    for c in data['cuts']:
        f=folder/c['file']
        if f.parent!=folder or f.name in seen or sha(f)!=c['sha256']:
            raise ValueError('invalid trial binding')
        seen.add(f.name)
        names=state_names(c['kind'])
        sk=separate_kinds(c['kind'])
        dims=acts[0][:2]+[cover[0][0] if j=='c' else (top if j=='t' else small)[0][l] for l,j in enumerate(sk)] if sk else acts[0]
        with np.load(f,allow_pickle=False) as store:
            st=[store[k] for k in names]
        if any(x.dtype!=np.int32 or x.shape!=(len(a.states),2) for x,a in zip(st,dims)):
            raise ValueError('invalid Gaussian integer state')
        if check_strip_trial(c['kind'],st,acts,top,small,cover)!=0:
            raise ValueError('nonzero entry in the full row marginal difference')
        rows.append(trial_line(acts,top,small,cover,st,c['kind'],groups,sg))
    weights,ub=combine(rows)
    if list(map(F,[c['weight'] for c in data['cuts']]))!=weights or F(data['ceiling'])!=ub:
        raise ValueError('unbalanced slopes or wrong ceiling')
    if any(q<=0 for q in weights):
        raise ValueError('expected a strictly positive nine-cut mixture')
    receipt=dict(schema='adjacent-row-ceiling-replay-v1',status='VERIFIED_RELAXATION_CEILING',
                 model_sha256=MODEL_SHA,ceiling_manifest_sha256=sha(folder/'overlap_ceiling.json'),
                 ceiling=str(ub),target_scope='three by three; eight weights and full shared row',
                 row_dimension=512,independent_traceless_real_coordinates=512**2-1,
                 max_integer_row_difference=0,cancelled_weight_slopes=8,cut_count=len(rows))
    dest=folder/'receipt.json'
    if dest.exists() and json.loads(dest.read_bytes())!=receipt:
        raise ValueError('ceiling replay differs from the earlier receipt')
    if not dest.exists(): save(dest,receipt)
    print('REPLAYED ROW-CONSISTENT CEILING',float(ub),'seconds',time.monotonic()-start,flush=True)
    return ub

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['build','verify']);p.add_argument('dir',type=Path)
    p.add_argument('--cap',type=float,default=-29.6);a=p.parse_args()
    if a.action=='verify': replay(a.dir)
    else: construct(a.dir,a.cap)
