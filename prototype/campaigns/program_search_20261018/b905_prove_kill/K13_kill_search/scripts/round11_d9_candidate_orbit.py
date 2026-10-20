"""Explicit signed-isometry conjugacy of the 35 filtration candidates."""
from collections import deque
from pathlib import Path
import hashlib
import json
import os

from algebra import affine_solve, echelon, nullspace, pack, parity, rank, reduce, span
from round10_d9_mixed import Engine, ROOT, peak_bytes
from round11_d9_image import multiply


def canonical(rows):
    rows=echelon(rows)
    for i,r in enumerate(rows):
        for j in range(i+1,len(rows)):
            if rows[j]>>(r.bit_length()-1)&1:rows[j]^=r
    return tuple(rows)


def inverse(g):
    q=[0]*40
    for i,j in enumerate(g['permutation']):q[j]=i
    return dict(sign_mask=sum(((g['sign_mask']>>q[i])&1)<<i for i in range(40)),permutation=q)


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    names=['results/round11_d9_filtration.json','results/round9_d9_full_images.json',
           'results/round8_d9_frame.json','results/round6_bw40_d9.json']
    data,full,frame,_=[json.loads((ROOT/n).read_text()) for n in names]
    parent=next(r for r in full['records'] if (r['class_index'],r['section_index'])==(48,0))
    original=[dict(sign_mask=(1<<40)-1,permutation=list(range(40)))]+parent['nonnegation_generators']
    signs=[(i,g['sign_mask']) for i,g in enumerate(original) if g['permutation']==list(range(40))]
    permgens=[(i,g) for i,g in enumerate(original) if g['permutation']!=list(range(40))]
    assert len(signs)==19 and len(permgens)==4
    sections={}
    for word in range(16):
        g=dict(sign_mask=0,permutation=list(range(40)));coefficient=0
        for k,(i,s) in enumerate(permgens):
            if word>>k&1:g=multiply(g,s);coefficient^=1<<i
        sections[tuple(g['permutation'])]=(g,coefficient)
    def coordinates(g):
        h,coefficient=sections[tuple(g['permutation'])]
        delta=multiply(g,h)['sign_mask']
        sol=affine_solve([(pack((s>>k)&1 for i,s in signs),(delta>>k)&1) for k in range(40)],19)
        assert sol['consistent'] and not sol['kernel']
        for j,(i,s) in enumerate(signs):
            if sol['particular']>>j&1:coefficient^=1<<i
        return coefficient
    labels=frame['coordinate_labels_F2_5'];places={labels[i]:i for i in range(32)}
    image=echelon([labels[g['permutation'][i]]^labels[i] for _,g in permgens for i in range(32)])
    assert len(image)==1
    line=image[0];basis=[line]
    for i in range(5):
        if rank(basis+[1<<i])>len(basis):basis.append(1<<i)
    values=span(basis);encode={x:i for i,x in enumerate(values)}
    permutations=[]
    for cycle in (True,False):
        mapping=[]
        for x in range(32):
            y=encode[x]
            if cycle:y=(y&1)|(((y>>1)&7)<<2)|(((y>>4)&1)<<1)
            else:y^=((y>>2)&1)<<1
            mapping.append(values[y])
        permutations.append([places[mapping[labels[i]]] if i<32 else i for i in range(40)])
    e=Engine();ann=nullspace([s for _,s in signs],40);normalizers=[]
    for p in permutations:
        qi=e.inverse[p];constant=e.z @ qi;assert not (constant%2).any()
        equations=[(pack(e.z[i,k]*qi[k,j] for k in range(40)),int(constant[i,j]//2)%2)
                   for i in range(40) for j in range(40)]
        ip=[p.index(i) for i in range(40)]
        for _,g in permgens:
            q=g['permutation'];conjugated_p=[p[q[ip[i]]] for i in range(40)]
            target,_=sections[tuple(conjugated_p)]
            constant_mask=sum(((g['sign_mask']>>ip[i])&1)<<i for i in range(40))^target['sign_mask']
            for row in ann:
                coeff=0
                for i in range(40):
                    if row>>i&1:coeff^=(1<<ip[i])^(1<<q[ip[i]])
                equations.append((coeff,parity(row&constant_mask)))
        sol=affine_solve(equations,40);assert sol['consistent']
        g=dict(sign_mask=sol['particular'],permutation=p);ig=inverse(g)
        matrix=e.matrix(g);assert (matrix @ e.gram @ matrix.T==e.gram).all()
        action=[coordinates(multiply(multiply(ig,s),g)) for s in original]
        assert rank(action)==23
        normalizers.append(dict(isometry=g,image_action=action))
    candidates=data['codimension_five_candidates']
    keys={canonical(r['image_word_basis']):r['candidate_index'] for r in candidates}
    assert len(keys)==35
    queue=deque([0]);paths={0:[]};transitions=[]
    while queue:
        i=queue.popleft();basis=candidates[i]['image_word_basis']
        for j,g in enumerate(normalizers):
            moved=[]
            for v in basis:
                w=0
                for k,a in enumerate(g['image_action']):
                    if v>>k&1:w^=a
                moved.append(w)
            target=keys[canonical(moved)]
            transitions.append([i,j,target])
            if target not in paths:paths[target]=paths[i]+[j];queue.append(target)
    assert len(paths)==35
    out=dict(status='ALL_35_CANDIDATES_EXPLICITLY_CONJUGATE',normalizers=normalizers,
             transitions=transitions,paths_from_candidate_zero={str(k):v for k,v in sorted(paths.items())},
             common_fixed_line=line,field_coordinate_table=values,
             maximum_resident_set_bytes=peak_bytes(),
             source_sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round11_d9_candidate_orbit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['status'],flush=True)


if __name__=='__main__':main()
