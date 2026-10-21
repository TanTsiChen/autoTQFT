"""Focused action/solver comparison; invoked inside an existing PBS allocation."""
from contextlib import nullcontext
from pathlib import Path
import json
import resource
import sys
import time
from unittest.mock import patch

import numpy as np
from threadpoolctl import threadpool_info

from autotqft.lattice import interpret
from autotqft.lattice.physical_conditions import resolve_charges
from autotqft.numerical import ed, product_rows, records
from autotqft.numerical.hamiltonian import Hamiltonian


def run(input_root, case, shape, mode, kind, *, count=4, momentum=None):
    started = time.monotonic()
    root = Path(input_root)/case
    document = json.loads((root/'model.json').read_text())
    document['instance']['shape'] = list(shape)
    model = interpret(document)
    charges = resolve_charges(model, json.loads((root/'physical_conditions.json').read_text()))
    h = Hamiltonian(model)
    construction = time.monotonic()-started
    t = time.monotonic()
    with (patch.object(product_rows,'compile_action',return_value=None) if mode=='numpy' else nullcontext()):
        if momentum is None:
            action, rows = h.sector(**charges)
        else:
            space = h.translations([0,1], **charges)
            action, coordinates = space.sector(momentum)
            rows = coordinates.indices
    assembly = time.monotonic()-t
    result = {'case':case,'shape':shape,'mode':mode,'kind':kind,'momentum':momentum,
        'dimension':action.shape[0],'physical_support_dimension':len(rows),
        'ambient_dimension':h.basis.dimension,'scalar_dtype':str(action.dtype),
        'product_count':len(h.products),'construction_seconds':construction,
        'action_construction_seconds':assembly,
        'libraries':[{k:r.get(k) for k in ('internal_api','user_api','num_threads','version')}
                     for r in threadpool_info()]}
    if kind=='solve':
        t = time.monotonic()
        energies, states, diagnostic = ed.solve(action,count,method='gd',seed=83)
        result.update(solve_seconds=time.monotonic()-t,energies=energies,diagnostics=diagnostic)
        # Re-evaluate returned rays with the original, independent NumPy action.
        with patch.object(product_rows,'compile_action',return_value=None):
            plain, plain_rows = h.sector(**charges)
        full = states if momentum is None else coordinates.expand(states)
        assert np.array_equal(plain_rows, rows)
        t = time.monotonic()
        residuals = np.linalg.norm(plain@full-full*energies,axis=0)
        result.update(independent_residuals=residuals,receiving_seconds=time.monotonic()-t)
        np.savez(Path.cwd()/(case+'-'+mode+'-solve.npz'),energies=energies,states=states)
    else:
        rng = np.random.default_rng(123)
        values = rng.normal(size=(action.shape[0],4)).astype(action.dtype)
        if action.dtype.kind=='c':values += 1j*rng.normal(size=values.shape)
        t = time.monotonic();first = action@values[:,0]
        result['first_matvec_seconds'] = time.monotonic()-t
        result['timings'] = {}
        for width in (1,4):
            x = values[:,0] if width==1 else values
            times=[]
            for _ in range(3):
                t=time.monotonic();answer=action@x;times.append(time.monotonic()-t)
            result['timings'][str(width)]=times
        with patch.object(product_rows,'compile_action',return_value=None):
            if momentum is None:other,_=h.sector(**charges)
            else:other,_=space.sector(momentum)
        expected=other@values
        result['action_absolute_difference']=np.linalg.norm(answer-expected)
        result['action_relative_difference']=np.linalg.norm(answer-expected)/np.linalg.norm(expected)
        assert result['action_relative_difference']<2e-13
    result['total_seconds']=time.monotonic()-started
    result['peak_rss_bytes']=(1 if sys.platform == 'darwin' else 1024)*resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    name=case+'-'+mode+'-'+kind+('-momentum' if momentum is not None else '')+'.json'
    Path(name).write_text(json.dumps(records.json_values(result),indent=2)+'\n')
    print(json.dumps(records.json_values(result)),flush=True)


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input_root', type=Path)
    parser.add_argument('case')
    parser.add_argument('mode', choices=('numpy', 'compiled'))
    parser.add_argument('kind', choices=('action', 'solve'))
    parser.add_argument('--shape', type=int, nargs='+', required=True)
    parser.add_argument('--count', type=int, default=4)
    parser.add_argument('--momentum', type=int, nargs='+')
    args = parser.parse_args()
    run(args.input_root, args.case, args.shape, args.mode, args.kind,
        count=args.count, momentum=args.momentum)
