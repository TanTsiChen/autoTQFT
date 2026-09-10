"""Complete cubic-bond ED qualification with independent full spin oracles."""
from fractions import Fraction
from pathlib import Path
import argparse
import hashlib
import itertools
import json
import time
import numpy as np
from scipy import linalg
from autotqft.realization import ed_qualification, majorana_reference


GRAPHS = {
    'tetrahedron':(4, list(itertools.combinations(range(4), 2))),
    'bipartite_six':(6, [(i, j) for i in range(3) for j in range(3, 6)]),
    'triangular_prism':(6, [(0,1),(1,2),(0,2),(3,4),(4,5),(3,5),(0,3),(1,4),(2,5)]),
    'cube':(8, [(i, i ^ (1 << j)) for i in range(8) for j in range(3) if i < (i ^ (1 << j))]),
    'mobius_eight':(8, [(i, (i+1) % 8) for i in range(8)] + [(i, i+4) for i in range(4)])}


def terms_for_graph(graph, seed, *, equal=False):
    n, edges = GRAPHS[graph]
    rng = np.random.default_rng(seed)
    permutation = rng.permutation(n)
    axes = [iter(rng.permutation([1, 2, 3])) for _ in range(n)]
    terms = {}
    for a, b in edges:
        x, z = 0, 0
        for v in (a, b):
            axis = next(axes[v])
            x |= int(axis & 1) << int(permutation[v])
            z |= int((axis >> 1) & 1) << int(permutation[v])
        terms[x, z] = Fraction(1) if equal else Fraction(int(rng.choice([-7,-3,-1,1,2,5])), int(rng.choice([1,2,3])))
    return terms, n


def spin_matrix(terms, n):
    # Independent tensor construction, including complex local-axis mixtures.
    paulis = {(0,0):np.eye(2), (1,0):np.array([[0,1],[1,0]]),
              (0,1):np.diag([1,-1]), (1,1):np.array([[0,-1j],[1j,0]])}
    out = np.zeros((1 << n, 1 << n), dtype=complex)
    for (x, z), coefficient in terms.items():
        matrix = np.ones((1,1))
        for v in range(n):
            matrix = np.kron(matrix, paulis[(x >> v) & 1, (z >> v) & 1])
        out += float(coefficient)*matrix
    return out


def make_case(graph, seed, fault):
    if graph not in GRAPHS or type(seed) is not int or seed < 0 or fault not in {'none','omit_lowest','biased_boundary'}:
        raise ValueError('Declare a supported cubic graph, nonnegative seed and fault mode.')
    terms, n = terms_for_graph(graph, seed, equal=seed % 4 == 0)
    if seed % 4 >= 2:
        terms[1,0] = Fraction(1,2**15)
        terms[0,2] = Fraction(-1,2**16)
    matrix = spin_matrix(terms,n)
    names = [f's{i}' for i in range(n)]
    paulis = {(1,0):'X',(0,1):'Z',(1,1):'Y'}
    document = {'format':'lattice-model@v2','id':'generated_cubic_bond_control',
        'units':{'energy':'E0','length':'a'},
        'lattice':{'vectors':[[1]],'basis':[{'id':name,'position':[i]} for i,name in enumerate(names)]},
        'local_spaces':{'Q':{'basis':{'states':[0,1]},'operators':{
            'X':{'matrix':[[0,1],[1,0]]},'Z':{'matrix':[[1,0],[0,-1]]},
            'Y':{'matrix':[[0,{'complex':[0,-1]}],[{'complex':[0,1]},0]]}}}},
        'assignment':{name:'Q' for name in names},'reference_order':{'axes':[0],'basis':names},
        'domains':{'cell':{'members':names,'patterns':[{'id':'r','members':{
            name:{'basis':name,'offset':[0]} for name in names}}]}},
        'terms':[{'id':f't{i}','domain':'cell','coefficient':{'rational':[c.numerator,c.denominator]},
            'operators':[['Q',paulis[(x >> v) & 1,(z >> v) & 1],names[v]] for v in range(n) if ((x | z) >> v) & 1]}
            for i,((x,z),c) in enumerate(terms.items())],
        'instance':{'shape':[1],'periodic':[False],'parameters':{}}}
    values, states = linalg.eigh(matrix,driver='evd')
    residuals = np.linalg.norm(matrix @ states-states*values,axis=0)
    resolution = float(max(np.max(residuals),16*np.finfo(float).eps*max(1.,float(np.max(np.abs(values))))))
    maximum = min(32,len(matrix)//10)
    boundaries = np.flatnonzero(np.diff(values)>4*resolution)+1
    ground = int(boundaries[0]) if len(boundaries) else len(matrix)
    # An energy-resolved splitting need not have an accurately resolved
    # individual eigenvector. Allocate a useful ground-containing subspace
    # only when the independent oracle can assess its requested precision.
    # This is a qualification requirement, never input to the ED policy.
    oracle_prefixes = []
    for q in map(int,boundaries):
        if q+2 > maximum:
            break
        separation = float(values[q]-values[q-1])-2*resolution
        leakage = (float(np.linalg.norm(residuals[:q])) + np.sqrt(q)*resolution)/separation
        oracle_prefixes.append({'q':q,'leakage_estimate':float(leakage),'qualified':bool(leakage <= 1e-5/16)})
    first = next((row['q'] for row in oracle_prefixes if row['qualified']),None)
    required = [first] if fault=='none' and first is not None else []
    return {'family':graph,'seed':seed,'fault':fault,'dimension':len(matrix),'document':document,
        'physical_document':True,'matrix':matrix,'oracle_values':values,'oracle_states':states,
        'oracle_residuals':residuals,'oracle_resolution':resolution,'analytic_spectrum':None,
        'matrix_sha256':hashlib.sha256(matrix.tobytes()).hexdigest(),'required_counts':required,
        'oracle_energy_ground_count':ground,'oracle_subspace_allocation':oracle_prefixes,
        'recovery_requirement':'first oracle-qualified ground-containing subspace; no fixed physical manifold',
        'options':{'initial_count':1 if n==4 else 2,'max_count':maximum,'minimum_count':min(8,maximum),
            'solver':'adaptive','max_iterations':160,'subspace_max_basis':min(128,len(matrix)-1),
            'memory_bytes':2**30,'count_max_sectors':256,'seed':200000+seed,
            'tolerance':1e-8,'subspace_tolerance':1e-5}}


def campaign(output, *, graphs, seeds, faults):
    if (not all((graphs,seeds,faults)) or any(len(set(x))!=len(x) for x in (graphs,seeds,faults))):
        raise ValueError('Declare nonempty unique graph, seed and fault inventories.')
    output = Path(output); output.mkdir(exist_ok=False,parents=True)
    planned = list(itertools.product(graphs,seeds,faults))
    (output/'plan.json').write_text(json.dumps({'graphs':graphs,'seeds':seeds,'faults':faults,'cases':len(planned)},indent=2)+'\n')
    rows = []
    for i,(graph,seed,fault) in enumerate(planned):
        identity = f'{graph}-s{seed}-{fault}'
        print(json.dumps({'phase':'bond_qualification_start','case':identity,'completed':i,'total':len(planned)}),flush=True)
        case, summary, started = None, None, time.monotonic()
        try:
            case = make_case(graph,seed,fault)
            # The ordinary producer, not the oracle, constructs count proofs.
            counts = majorana_reference.interval_counts(case['document'],memory_bytes=2**30,
                max_sectors=256,requested_count=case['options']['max_count'])
            if counts['status']!='counted_reference':
                raise ValueError('Complete recognized reference unexpectedly unavailable: '+counts['reason'])
            for row in counts['intervals']:
                q = row['count'];values=case['oracle_values'];allowance=case['oracle_resolution']
                inside = float(Fraction(*row['inside_upper_bound']['rational']))
                outside = float(Fraction(*row['outside_lower_bound']['rational']))
                if values[q-1] > inside+allowance or values[q] < outside-allowance:
                    raise ValueError('Exact count interval excludes an independent physical eigenvalue.')
            record,summary = ed_qualification.run_case(case)
            record['count_evidence'] = counts
        except Exception as exc:
            record = {'status':'failed','errors':[{'kind':'execution_or_assessment_failure','type':type(exc).__name__,'message':str(exc)}]}
        record.update(id=identity,graph=graph,seed=seed,fault=fault,elapsed_seconds=time.monotonic()-started)
        if case is not None:
            record.update({k:case[k] for k in ('dimension','matrix_sha256','options','required_counts',
                'oracle_energy_ground_count','oracle_subspace_allocation','recovery_requirement')})
            record['oracle_energies'] = case['oracle_values'].tolist()
            if record['status']!='passed':
                np.savez(output/(identity+'.oracle.npz'),matrix=case['matrix'],energies=case['oracle_values'],states=case['oracle_states'])
                (output/(identity+'.physical.json')).write_text(json.dumps(case['document'],indent=2)+'\n')
        if summary is not None:
            (output/(identity+'.summary.json')).write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
        (output/(identity+'.json')).write_text(json.dumps(record,indent=2,allow_nan=False)+'\n')
        row = {k:record[k] for k in ('id','graph','seed','fault','status','errors','elapsed_seconds')}
        rows.append(row)
        print(json.dumps({'phase':'bond_qualification_return',**row,'completed':i+1,'total':len(planned)}),flush=True)
    result = {'status':'passed' if all(r['status']=='passed' for r in rows) else 'failed',
              'planned':len(planned),'completed':len(rows),'cases':rows}
    (output/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan',required=True);parser.add_argument('--output',required=True)
    args=parser.parse_args()
    result=campaign(args.output,**json.loads(Path(args.plan).read_text()))
    raise SystemExit(0 if result['status']=='passed' else 1)
