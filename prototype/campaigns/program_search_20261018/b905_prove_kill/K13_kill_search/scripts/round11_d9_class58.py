"""All hyperplanes of containing image (58,0), with signed normalizers."""
from pathlib import Path
import hashlib
import json
import os
import subprocess

import numpy as np

from algebra import echelon, nullspace, pack, parity, rank, reduce, span
from round10_d9_eighth_phases import eliminate
from round10_d9_mixed import Engine, ROOT, peak_bytes
from round11_d9_image import binary_lift, multiply, word_generators
from round11_d9_normalizer import Normalizer


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    names=['results/round9_d9_full_images.json','results/round8_d9_frame.json','results/round6_bw40_d9.json']
    full,frame,_=[json.loads((ROOT/n).read_text()) for n in names]
    parent=next(r for r in full['records'] if (r['class_index'],r['section_index'])==(58,0))
    engine=Engine();n=Normalizer(engine,parent)
    labels=frame['coordinate_labels_F2_5'];places={labels[i]:i for i in range(32)}
    common_image=echelon([labels[g['permutation'][i]]^labels[i] for _,g in n.permgens for i in range(32)])
    assert len(common_image)==2
    basis=list(common_image)
    for i in range(5):
        if rank(basis+[1<<i])>len(basis):basis.append(1<<i)
    values=span(basis);coordinates={x:i for i,x in enumerate(values)}
    changes=[lambda y:(y&28)|((y&1)<<1)|((y>>1)&1),lambda y:y^((y>>1)&1),
             lambda y:(y&3)|(((y>>2)&3)<<3)|(((y>>4)&1)<<2),lambda y:y^(((y>>3)&1)<<2)]
    permutations=[]
    for change in changes:
        mapping=[values[change(coordinates[x])] for x in range(32)]
        permutations.append([places[mapping[labels[i]]] if i<32 else i for i in range(40)])
    roots=frame['D9_root_axes'];cycle=list(range(40));swap=cycle.copy()
    for i,j in zip(roots,roots[1:]+roots[:1]):cycle[i]=j
    swap[roots[0]],swap[roots[1]]=roots[1],roots[0]
    normalizers=[n.lift(p) for p in permutations+[cycle,swap]]
    signs=echelon(frame['sign_kernel_basis']);equations=[]
    for _,g in n.permgens:
        p=g['permutation']
        differences=[s^sum(((s>>p[i])&1)<<i for i in range(40)) for s in signs]
        equations += [pack(parity(a&d) for d in differences) for a in n.ann]
    coordinate_space=nullspace(equations,24)
    normal_signs=[];base=echelon(s for _,s in n.signs)
    for word in coordinate_space:
        mask=0
        for i,s in enumerate(signs):
            if word>>i&1:mask^=s
        if reduce(mask,base):normal_signs.append(mask);base=echelon(base+[mask])
    for mask in normal_signs:
        g=dict(sign_mask=mask,permutation=list(range(40)))
        action=[n.coordinates(multiply(multiply(g,s),g)) for s in n.original]
        normalizers.append(dict(isometry=g,image_action=action))
    action_path=ROOT/'results/round11_d9_class58_action.txt'
    action_path.write_text(f'21 {len(normalizers)}\n'+'\n'.join(' '.join(map(str,g['image_action'])) for g in normalizers)+'\n')
    executable=ROOT/'results/round11_d9_covector_orbits'
    subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'scripts/round11_d9_covector_orbits.cpp'),'-o',str(executable)],check=True)
    raw=ROOT/'results/round11_d9_class58_orbits.json'
    with raw.open('w') as stream:subprocess.run([str(executable),str(action_path)],check=True,stdout=stream)
    orbits=json.loads(raw.read_text());assert sum(r['orbit_size'] for r in orbits)==2**21-1
    print('normalizers',len(normalizers),'hyperplane orbits',len(orbits),flush=True)
    records=[]
    output_path=ROOT/'results/round11_d9_class58.json'
    def save(complete):
        out=dict(status='COMPLETE_CLASS58_HYPERPLANE_LIFT_COVER' if complete else 'IN_PROGRESS',
                 complete=complete,normalizers=normalizers,orbits=records,
                 all_images_excluded=all(not r['consistent'] for r in records),
                 full_branch_closed=False,maximum_resident_set_bytes=peak_bytes(),
                 source_sha256={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                                for name in names+['results/round11_d9_class58_orbits.json']})
        output_path.write_text(json.dumps(out,indent=2)+'\n')
    for index,orbit in enumerate(orbits):
        phi=orbit['representative'];basis=nullspace([phi],21);generators=word_generators(parent,basis)
        record=dict(orbit_index=index,**orbit,image_word_basis=basis,generators=generators)
        if not (phi&1):
            lift=binary_lift(engine,generators)
            record.update(phase_modulus=2,consistent=lift['consistent'],lift=lift)
        else:
            md=[engine.matrix(g) for g in generators];dimension=40*len(md);blocks=[];origins=[]
            for i,s in enumerate(md):
                block=np.zeros((40,dimension+1),dtype=np.int16)
                block[:,40*i:40*(i+1)]=engine.identity+s;block[:,-1]=4*engine.correction(s,s)
                blocks.append(block);origins.extend(['square',i,k] for k in range(40))
                for j,t in enumerate(md[:i]):
                    block=np.zeros((40,dimension+1),dtype=np.int16)
                    block[:,40*i:40*(i+1)]=t-engine.identity;block[:,40*j:40*(j+1)]=engine.identity-s
                    block[:,-1]=4*(engine.correction(s,t)^engine.correction(t,s))
                    blocks.append(block);origins.extend(['commutator',i,j,k] for k in range(40))
            matrix=np.concatenate(blocks)%8;sol=eliminate(matrix)
            record.update(phase_modulus=8,consistent=sol['consistent'])
            if not sol['consistent']:
                chosen=sol['selected_original_rows'];cert=eliminate(matrix[chosen],trace=True)
                assert not cert['consistent']
                record['contradiction']=[dict(origin=origins[k],multiplier=int(w)) for k,w in zip(chosen,cert['combination']) if w]
        records.append(record)
        if len(records)%10==0 or record['consistent']:
            save(False);print('hyperplanes',len(records),'/',len(orbits),'lift survivors',sum(r['consistent'] for r in records),flush=True)
        assert peak_bytes()<3*1024**3
    save(True)
    print('COMPLETE','survivors',sum(r['consistent'] for r in records),flush=True)


if __name__=='__main__':main()
