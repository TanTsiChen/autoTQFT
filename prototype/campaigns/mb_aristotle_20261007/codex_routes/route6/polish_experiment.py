"""Continue saved local minima to distinguish iteration caps from convergence."""
import argparse
import json
from pathlib import Path
import time

import numpy as np
from scipy import linalg
from scipy.optimize import least_squares

from izumi_experiment import Branch,GramProblem,affine_basis,report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('files',nargs='+',type=Path)
    p.add_argument('--max-nfev',type=int,default=1500)
    args=p.parse_args()
    out=Path('results/polished');out.mkdir(exist_ok=True,parents=True)
    for file in args.files:
        data=np.load(file)
        br=Branch(**json.loads(str(data['branch'])))
        b0,Z,err,_=affine_basis(br)
        problem=GramProblem(br,b0,Z)
        x=data['x']
        assert np.max(abs(problem.b(x)-data['b']))<1e-10
        before=linalg.norm(problem.fun(x))
        begin=time.monotonic()
        sol=least_squares(problem.fun,x,jac=problem.jac,method='lm',max_nfev=args.max_nfev,
                          ftol=1e-13,xtol=1e-13,gtol=1e-13)
        b=problem.b(sol.x)
        row={'label':br.label(),'source':str(file),'branch':br.__dict__,
             'affine_real_dim':Z.shape[-1],'seconds':time.monotonic()-begin,
             'before_gram_l2':float(before),'after_gram_l2':float(linalg.norm(sol.fun)),
             'nfev':sol.nfev,'optimality':float(sol.optimality),'status':int(sol.status),
             'best':report(br,b)}
        (out/(br.label()+'.json')).write_text(json.dumps(row,indent=2)+'\n')
        np.savez_compressed(out/(br.label()+'.npz'),b=b,x=sol.x,branch=json.dumps(br.__dict__))
        print(json.dumps({k:row[k] for k in ('label','before_gram_l2','after_gram_l2','nfev','optimality','status','seconds')}),flush=True)


if __name__=='__main__': main()
