"""Aggregate saved runs without re-optimizing or interpreting failures as proofs."""
from collections import defaultdict
import json
from pathlib import Path

import numpy as np


def main():
    cases=defaultdict(list)
    for path in Path('results').rglob('*.jsonl'):
        for line in path.read_text().splitlines():
            r=json.loads(line)
            if 'branch' not in r:continue
            cases[r['branch']['n'],len(r['branch']['charges'])].append((r,path))
    for folder in ('matrix_free','matrix_free_polished','polished'):
        for path in Path('results',folder).glob('*.json'):
            r=json.loads(path.read_text())
            if 'best' in r:
                cases[r['branch']['n'],len(r['branch']['charges'])].append((r,path))
    output={'norm_definition':'R=sqrt(||p4||_F^2+||p5||_F^2); all entries unscaled as printed by Izumi.',
            'Cstar':[],'spherical_restricted':[],'limitations':[
                'Random local starts and incomplete branch coverage do not prove nonexistence.',
                'The larger target spherical searches use an unproved-as-general candidate family.',
                'Iteration-limited results are recorded separately from stationary local minima.',
                'No new exclusion of an entire surviving fusion ring and no k>=3 category were obtained.']}
    for (n,k),rows in sorted(cases.items()):
        complete=[(r,p) for r,p in rows if 'p4' in r.get('best',{})]
        best,path=min(complete,key=lambda rp:np.hypot(rp[0]['best']['p4']['l2'],rp[0]['best']['p5']['l2']))
        random_rows=[r for r,_ in rows if not r.get('resume_source')]
        starts=[s for r in random_rows for s in r.get('starts',[])]
        bstats=best['best']
        result={'n':n,'k':k,'unique_discrete_branches':len({r['label'] for r,_ in rows}),
                'random_start_records':len(starts),'capped_starts':sum(s.get('status')==0 and s.get('nfev',0)>0 for s in starts),
                'best_R':float(np.hypot(bstats['p4']['l2'],bstats['p5']['l2'])),
                'best_p4_max':bstats['p4']['max_abs'],'best_p5_max':bstats['p5']['max_abs'],
                'best_p10_max':bstats['p10']['max_abs'],
                'linear_max_at_best':max(bstats[p]['max_abs'] for p in ('p1','p2','p3','p6','p7','p8','p9')),
                'best_label':best['label'],'best_source':str(path),
                'solution_branches':sorted({r['label'] for r,_ in rows if r.get('status')=='numerical_solution'})}
        if 'optimality' in best:result['best_optimality']=best['optimality']
        elif best.get('starts'):
            result['best_optimality']=min(best['starts'],key=lambda s:s['gram_l2'])['optimality']
        npz=path.parent/(best['label']+'.npz')
        if npz.exists():
            b=np.load(npz)['b'];B=b.transpose(0,1,3,2,4).reshape(n,k*k,k*k)
            d=(n*k+np.sqrt((n*k)**2+4*n))/2;delta=np.eye(k).ravel()
            target=np.broadcast_to(np.eye(k*k)/n,B.shape).copy();target[0]-=np.outer(delta,delta)/d
            residual=B.conj().transpose(0,2,1) @ B-target
            diagonal=np.diagonal(residual,axis1=1,axis2=2)
            result['p4_l2_by_group']=[float(np.linalg.norm(x)) for x in residual]
            result['p4_diagonal_l2']=float(np.linalg.norm(diagonal))
            result['p4_offdiagonal_l2']=float(np.sqrt(max(np.linalg.norm(residual)**2-np.linalg.norm(diagonal)**2,0)))
        output['Cstar'].append(result)
    for folder in ('spherical','sparse_spherical'):
        for path in Path('results',folder).glob('*.json'):
            r=json.loads(path.read_text());br=r['branch']
            output['spherical_restricted'].append({'n':br['n'],'k':len(br['charges']),
                'dimension_sign':br.get('dimension_sign',1),
                'label':r['label'],'complex_dimension':r['complex_dim'],'random_starts':len(r['starts']),
                'best_inverse_quadratic_l2':min(s['inverse_quadratic_l2'] for s in r['starts']),
                'full_inverse_max':r['full_inverse_max'],'equation19_sample':r.get('equation19_sample'),
                'full_pentagon_verification':r.get('full_pentagon_verification'),'source':str(path)})
    Path('results/findings.json').write_text(json.dumps(output,indent=2)+'\n')
    for r in output['Cstar']:
        print(json.dumps({key:r[key] for key in ('n','k','unique_discrete_branches','random_start_records','capped_starts','best_R','best_p4_max','best_p10_max','best_optimality')}))
    print('restricted spherical',json.dumps(output['spherical_restricted']))


if __name__=='__main__': main()
