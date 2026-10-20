"""Build the exact action on sign hyperplanes and test each orbit image."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess

import numpy as np

from algebra import affine_solve, echelon, nullspace, pack, parity, rank
from round10_d9_mixed import Engine, ROOT, peak_bytes


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name == 'instrMCPdev'
    parser=argparse.ArgumentParser()
    parser.add_argument('--prepare-only',action='store_true')
    args=parser.parse_args()
    frame=json.loads((ROOT/'results/round8_d9_frame.json').read_text())
    basis=echelon(frame['sign_kernel_basis'])
    labels=frame['coordinate_labels_F2_5']
    places={labels[i]:i for i in range(32)}
    roots=frame['D9_root_axes']
    perms=[]
    for mapping in [lambda x:((x<<1)&31)|(x>>4),lambda x:x^(((x>>1)&1)<<0)]:
        perms.append([places[mapping(labels[i])] if i<32 else i for i in range(40)])
    for shift in (True,False):
        p=list(range(40))
        if shift:
            for i,j in zip(roots,roots[1:]+roots[:1]):p[i]=j
        else:p[roots[0]],p[roots[1]]=roots[1],roots[0]
        perms.append(p)
    def coordinates(mask):
        result=0
        for i in reversed(range(len(basis))):
            row=basis[i]
            if mask >> (row.bit_length()-1)&1:
                mask^=row;result^=1<<i
        assert not mask
        return result
    actions=[]
    for p in perms:
        action=[coordinates(sum(((s>>p[i])&1)<<i for i in range(40))) for s in basis]
        assert rank(action)==24
        actions.append(action)
    action_path=ROOT/'results/round10_d9_hyperplane_action.json'
    action_path.write_text(json.dumps(dict(sign_basis=basis,permutations=perms,dual_action_rows=actions),indent=2)+'\n')
    text_path=action_path.with_suffix('.txt')
    text_path.write_text('24 4\n'+'\n'.join(' '.join(map(str,a)) for a in actions)+'\n')
    if args.prepare_only:return
    executable=ROOT/'results/round10_d9_hyperplane_orbits'
    orbit_path=ROOT/'results/round10_d9_hyperplane_orbits.json'
    with orbit_path.open('w') as stream:
        subprocess.run([str(executable),str(text_path)],check=True,stdout=stream)
    orbits=json.loads(orbit_path.read_text())
    assert sum(r['orbit_size'] for r in orbits)==2**24-1
    e=Engine();records=[]
    for index,orbit in enumerate(orbits):
        functional=orbit['representative']
        coordinate_basis=nullspace([functional],24)
        signs=[]
        for x in coordinate_basis:
            value=0
            for i in range(24):
                if x>>i&1:value^=basis[i]
            signs.append(value)
        negation=(1<<40)-1
        # Hyperplanes omitting negation require arbitrary-denominator phases;
        # no sign-phase exclusion is claimed for them here.
        if parity(functional&coordinates(negation)):
            records.append(dict(**orbit,status='OMITS_NEGATION_REQUIRES_GENERAL_PHASES'))
            continue
        new=[negation]
        for s in signs:
            if rank(new+[s])>len(new):new.append(s)
        assert len(new)==23
        matrices=[e.matrix(dict(sign_mask=s,permutation=list(range(40)))) for s in new[1:]]
        equations=[];origins=[]
        for i,s in enumerate(matrices):
            rhs=e.correction(s,s)
            for k,row in enumerate(s):
                equations.append(((pack(row)^(1<<k))<<(40*i),int(rhs[k])))
                origins.append(['square',i,k])
            for j,t in enumerate(matrices[:i]):
                rhs=e.correction(s,t)^e.correction(t,s)
                for k in range(40):
                    equations.append((((pack(t[k])^(1<<k))<<(40*i))^((pack(s[k])^(1<<k))<<(40*j)),int(rhs[k])))
                    origins.append(['commutator',i,j,k])
        sol=affine_solve(equations,40*len(matrices),certificate=True)
        record=dict(**orbit,sign_generators=new,consistent=sol['consistent'])
        if sol['consistent']:
            record.update(status='ELEMENTARY_LIFT_REQUIRES_ANOMALY_ANALYSIS',solution=sol)
        else:
            record.update(status='NO_ELEMENTARY_FULL_HYPERPLANE_LIFT',contradiction=[dict(origin=origins[i],coefficient=str(equations[i][0]),rhs=equations[i][1]) for i in sol['contradiction_rows']])
        records.append(record)
        print('hyperplane orbit',index+1,'/',len(orbits),record['status'],flush=True)
    out=dict(status='HYPERPLANE_REDUCTION_ONLY',hyperplanes_covered=2**24-1,orbit_count=len(orbits),
             records=records,full_branch_closed=False,proper_subimage_enumeration_complete=False,
             maximum_resident_set_bytes=peak_bytes(),
             source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in [action_path,orbit_path,ROOT/'results/round6_bw40_d9.json',ROOT/'results/round8_d9_frame.json']})
    (ROOT/'results/round10_d9_hyperplanes.json').write_text(json.dumps(out,indent=2)+'\n')
    assert peak_bytes()<3*1024**3
    print(out['status'],'orbits',len(orbits),'MiB',round(peak_bytes()/2**20,1),flush=True)


if __name__=='__main__':main()
