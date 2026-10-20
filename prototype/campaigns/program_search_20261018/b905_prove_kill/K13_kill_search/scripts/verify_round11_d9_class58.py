"""Independent complete hyperplane orbits and lift exclusions for (58,0)."""
from pathlib import Path
import hashlib
import json
import os
import resource
import sys

import numpy as np
import sympy as sp

from verify_round9_d9 import kernel, pack, rank, same_space
from verify_round10_d9 import Replay

ROOT=Path(__file__).resolve().parents[1]


def verify_normalizers(parent,data,source):
    b=sp.Matrix(source['neighbour_basis']);a=b*sp.Matrix(source['frame_basis']).inv()
    z=np.array((4*a).tolist(),dtype=np.int64);qi=np.array(a.inv().tolist(),dtype=np.int64)
    gram=np.array((b*b.T/8).tolist(),dtype=np.int64)
    def matrix(g):
        signed=z.copy()
        for j in range(40):
            if g['sign_mask']>>j&1:signed[:,j]*=-1
        value=signed@qi[g['permutation']]
        assert not np.any(value%4)
        result=value//4
        assert np.array_equal(result@gram@result.T,gram)
        return result
    # Only matrices and cocycles are used below. An inconsistent parent has
    # no phase particular; zero here denotes the individual canonical lifts.
    model=dict(parent);model.setdefault('particular','0')
    if 'fixed_torus_basis' not in model:
        md=[-np.eye(40,dtype=np.int64)]+[matrix(g) for g in parent['nonnegation_generators']]
        model['fixed_torus_basis']=kernel([pack(s[:,j])^(1<<j) for s in md for j in range(40)],40)
    replay=Replay(model,dict(phase_quotient_basis=[]))
    def word(w):
        result=replay.identity.copy()
        for i in reversed(range(len(replay.matrices))):
            if w>>i&1:result=replay.matrices[i]@result
        return result
    actions=[]
    for normalizer in data['normalizers']:
        g=matrix(normalizer['isometry']);inv=sp.Matrix(g).inv();assert all(x.q==1 for x in inv)
        inv=np.array(inv.tolist(),dtype=np.int64);action=normalizer['image_action']
        assert len(action)==rank(action)==len(replay.matrices)
        for s,w in zip(replay.matrices,action):assert np.array_equal(inv@s@g,word(w))
        actions.append(action)
    return replay,matrix,word,actions


def orbit_masses(actions,records,n):
    tables=[]
    for action in actions:
        tables.append([np.array([pack((r&(x<<(8*p))).bit_count()%2 for r in action) for x in range(256)],dtype=np.uint32) for p in range(3)])
    owner=np.full(1<<n,-1,dtype=np.int16);queue=np.empty(1<<n,dtype=np.uint32)
    for index,record in enumerate(records):
        rep=record['representative'];assert owner[rep]==-1
        owner[rep]=index;queue[0]=rep;head=0;tail=1
        while head<tail:
            end=min(head+1024,tail);batch=queue[head:end];head=end
            for table in tables:
                images=table[0][batch&255]^table[1][(batch>>8)&255]^table[2][batch>>16]
                assert np.all((images>0)&(images<(1<<n)))
                used=owner[images]
                assert np.all((used==-1)|(used==index))
                new=np.unique(images[used==-1]);owner[new]=index
                queue[tail:tail+len(new)]=new;tail+=len(new)
        assert tail==record['orbit_size']
        if (index+1)%20==0:print('covector orbits',index+1,'verified',flush=True)
    assert np.count_nonzero(owner>=0)==(1<<n)-1 and owner[0]==-1


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    names=['results/round11_d9_class58.json','results/round9_d9_full_images.json','results/round6_bw40_d9.json']
    data,full,source=[json.loads((ROOT/n).read_text()) for n in names]
    assert data['complete'] and data['all_images_excluded'] and len(data['orbits'])==109
    for name,digest in data['source_sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    parent=next(r for r in full['records'] if (r['class_index'],r['section_index'])==(58,0))
    replay,matrix,word,actions=verify_normalizers(parent,data,source)
    orbit_masses(actions,data['orbits'],21)
    counts={2:0,8:0}
    for rec in data['orbits']:
        assert not rec['consistent'];phi=rec['representative'];basis=rec['image_word_basis']
        same_space(basis,kernel([phi],21));assert len(basis)==20
        md=[matrix(g) for g in rec['generators']]
        for w,s in zip(basis,md):assert np.array_equal(word(w),s)
        modulus=rec['phase_modulus'];assert modulus==(8 if phi&1 else 2)
        if modulus==2:
            assert basis[0]==1;md=md[1:];certificate=rec['lift']['contradiction']
        else:certificate=rec['contradiction']
        lhs=np.zeros(40*len(md),dtype=np.int64);rhs=0
        for row in certificate:
            origin=row['origin'];i=origin[1];k=origin[-1];s=md[i];weight=row.get('multiplier',1)
            assert 0<weight<modulus
            if origin[0]=='square':
                lhs[40*i:40*(i+1)]+=weight*(replay.identity+s)[k]
                value=int(replay.correction(s,s[k:k+1])[0])
                coefficient=(pack(s[k])^(1<<k))<<(40*i)
            else:
                assert origin[0]=='commutator';j=origin[2];t=md[j]
                lhs[40*i:40*(i+1)]+=weight*(t-replay.identity)[k]
                lhs[40*j:40*(j+1)]+=weight*(replay.identity-s)[k]
                value=int(replay.correction(s,t[k:k+1])[0]^replay.correction(t,s[k:k+1])[0])
                coefficient=((pack(t[k])^(1<<k))<<(40*i))^((pack(s[k])^(1<<k))<<(40*j))
            if modulus==2:assert coefficient==int(row['coefficient']) and value==row['rhs']
            rhs+=weight*(modulus//2)*value;counts[modulus]+=1
        assert not np.any(lhs%modulus) and rhs%modulus==modulus//2
    peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform!='darwin':peak*=1024
    assert peak<3*1024**3
    out=dict(status='PASS_ALL_2097151_CLASS58_HYPERPLANES_HAVE_NO_ELEMENTARY_LIFT',
             hyperplanes_excluded=2**21-1,normalizers_verified=len(actions),orbits_verified=109,
             binary_contradiction_rows_verified=counts[2],eighth_root_contradiction_rows_verified=counts[8],
             full_branch_closed=False,proper_subimage_enumeration_complete=False,
             maximum_resident_set_bytes=peak,
             source_sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round11_d9_class58_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['status'],'MiB',round(peak/2**20,1),flush=True)


if __name__=='__main__':main()
