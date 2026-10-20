"""Modulo-eight lift obstructions for hyperplanes omitting scalar negation.

The archived frame-normalization theorem covers arbitrary initial phases
by eighth-root characters.  We relax the additional frame-character
conditions, so a contradiction in this system is still an exclusion.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import time

import numpy as np

from algebra import nullspace
from round10_d9_mixed import Engine, ROOT, peak_bytes


def eliminate(matrix,trace=False):
    a=matrix.copy().astype(np.uint16)
    rows,columns=a.shape
    labels=np.arange(rows)
    operations=np.eye(rows,dtype=np.uint16) if trace else None
    pivot=0
    modulus=8
    selected=[]
    while modulus>1:
        for column in range(columns-1):
            candidates=np.flatnonzero(a[pivot:,column]&1)
            if not len(candidates):continue
            chosen=pivot+int(candidates[0])
            if chosen!=pivot:
                a[[pivot,chosen]]=a[[chosen,pivot]]
                labels[[pivot,chosen]]=labels[[chosen,pivot]]
                if trace:operations[[pivot,chosen]]=operations[[chosen,pivot]]
            selected.append(int(labels[pivot]))
            inverse=pow(int(a[pivot,column]),-1,modulus)
            a[pivot]=(a[pivot]*inverse)&(modulus-1)
            if trace:operations[pivot]=(operations[pivot]*inverse)&7
            below=np.flatnonzero(a[pivot+1:,column])+pivot+1
            factors=a[below,column].copy()
            if len(below):
                a[below]=(a[below]-factors[:,None]*a[pivot])&(modulus-1)
                if trace:operations[below]=(operations[below]-factors[:,None]*operations[pivot])&7
            pivot+=1
            if pivot==rows:break
        if pivot==rows:return dict(consistent=True)
        assert not np.any(a[pivot:,:-1]&1)
        bad=np.flatnonzero(a[pivot:,-1]&1)
        if len(bad):
            row=pivot+int(bad[0])
            result=dict(consistent=False,selected_original_rows=selected+[int(labels[row])])
            if trace:
                combination=(operations[row]*(modulus//2))&7
                check=(combination.astype(np.int64)@matrix.astype(np.int64))&7
                assert not np.any(check[:-1]) and check[-1]==4
                result['combination']=combination.tolist()
            return result
        a[pivot:]//=2
        modulus//=2
    return dict(consistent=True)


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    parser=argparse.ArgumentParser();parser.add_argument('--limit',type=int);args=parser.parse_args()
    action=json.loads((ROOT/'results/round10_d9_hyperplane_action.json').read_text())
    source=json.loads((ROOT/'results/round10_d9_hyperplanes.json').read_text())
    basis=action['sign_basis'];engine=Engine();records=[]
    for orbit_index,rec in enumerate(source['records']):
        if rec['status']!='OMITS_NEGATION_REQUIRES_GENERAL_PHASES':continue
        started=time.monotonic();signs=[]
        for row in nullspace([rec['representative']],24):
            mask=0
            for i,s in enumerate(basis):
                if row>>i&1:mask^=s
            signs.append(mask)
        matrices=[engine.matrix(dict(sign_mask=s,permutation=list(range(40)))) for s in signs]
        n=40*len(matrices);origins=[];blocks=[]
        for i,s in enumerate(matrices):
            block=np.zeros((40,n+1),dtype=np.int16)
            block[:,40*i:40*(i+1)]=engine.identity+s
            block[:,-1]=4*engine.correction(s,s)
            blocks.append(block);origins.extend(['square',i,k] for k in range(40))
            for j,t in enumerate(matrices[:i]):
                block=np.zeros((40,n+1),dtype=np.int16)
                block[:,40*i:40*(i+1)]=t-engine.identity
                block[:,40*j:40*(j+1)]=engine.identity-s
                block[:,-1]=4*(engine.correction(s,t)^engine.correction(t,s))
                blocks.append(block);origins.extend(['commutator',i,j,k] for k in range(40))
        matrix=np.concatenate(blocks,axis=0)%8
        result=eliminate(matrix)
        out=dict(orbit_index=orbit_index,representative=rec['representative'],orbit_size=rec['orbit_size'],
                 sign_generators=signs,phase_denominator=8,consistent=result['consistent'])
        if not result['consistent']:
            chosen=result['selected_original_rows']
            certificate=eliminate(matrix[chosen],trace=True)
            assert not certificate['consistent']
            out.update(status='NO_EIGHTH_ROOT_ELEMENTARY_LIFT',contradiction=[dict(origin=origins[row],multiplier=int(coefficient))
                       for row,coefficient in zip(chosen,certificate['combination']) if coefficient])
        else:
            out['status']='GENERAL_PHASE_LIFT_SURVIVOR'
        records.append(out)
        print('eighth phases',len(records),'orbit',orbit_index,out['status'],'seconds',round(time.monotonic()-started,2),flush=True)
        output=dict(status='ALL_TESTED' if not args.limit else 'LIMITED_RUN',records=records,
                    all_omitted_negation_orbits_checked=len(records)==40,maximum_resident_set_bytes=peak_bytes(),
                    source_sha256={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                                   for name in ['results/round10_d9_hyperplanes.json','results/round10_d9_hyperplane_action.json','results/round6_bw40_d9.json']})
        (ROOT/'results/round10_d9_eighth_phases.json').write_text(json.dumps(output,indent=2)+'\n')
        assert peak_bytes()<3*1024**3
        if args.limit and len(records)>=args.limit:break


if __name__=='__main__':main()
