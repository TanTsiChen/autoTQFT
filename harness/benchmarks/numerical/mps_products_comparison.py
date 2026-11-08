"""Complete selected-product calls against native transformed-test-state contractions.

Represented-state controls, not ground-state studies. Configure library threads
before invocation. Neither route truncates during the compared measurement.
"""
import argparse
import json
from pathlib import Path
import statistics
import time
import tracemalloc

import numpy as np
from tenpy.networks.mpo import MPOEnvironment
from tenpy.networks.terms import TermList

from autotqft.lattice import interpret
from autotqft.numerical import hamiltonian, mps_memory, mps_moments
from autotqft.numerical.mps_moments_test import native_ray, signature


def run(case, bonds, repeats):
    relative, shape, population = {
        '210': ('set-2/case-210/model.json', [2, 3], 9),
        '104': ('set-1/case-104/model.json', [3, 3], 6),
        '103': ('set-1/case-103/model.json', [3, 3], 6),
    }[case]
    document = json.loads((Path(__file__).parent/relative).read_text())
    document['instance']['shape'] = shape
    physical = interpret(document)
    length = len(hamiltonian.Hamiltonian(physical).basis.dimensions)
    model = hamiltonian.mpo(physical, charges=[[0, 1]]*length)
    sites = model.H_MPO.sites
    for site in sites:
        site.add_op('probeN', np.diag([0., 1.]), permute_dense=False)
    products = [[('probeN', i)] for i in range(4, 12)]
    products += [[('probeN', i), ('probeN', i+4)] for i in range(4, 12)]
    terms = TermList(products)
    rng = np.random.default_rng(411)
    ray = rng.normal(size=2**length)+1j*rng.normal(size=2**length)
    ray[[i.bit_count() != population for i in range(len(ray))]] = 0
    ray /= np.linalg.norm(ray)
    complete = native_ray(ray, sites, [population])
    for cap in bonds:
        state = complete.copy()
        state.compress_svd({'chi_max': cap, 'svd_min': 0., 'trunc_cut': 0.})
        before = signature(state)
        shift = float(np.real(model.H_MPO.expectation_value(state)))
        def native():
            values = []
            for product, strength in terms:
                test = state.copy()
                for name, i in product:
                    test.apply_local_op(i, name, unitary=False, renormalize=False, cutoff=0.)
                environment = MPOEnvironment(test, model.H_MPO, state)
                values.append(strength*(np.conj(test.norm)*state.norm*environment.full_contraction(0)
                                       -shift*test.overlap(state)))
                del environment, test
            return values
        def shared():
            return mps_moments.product_matrix_elements(
                state, model.H_MPO, state, terms, shift=shift)['matrix_elements']
        methods, times, results = {'native': native, 'shared': shared}, {'native': [], 'shared': []}, {}
        for repeat in range(repeats):
            for name in (('native', 'shared') if repeat % 2 == 0 else ('shared', 'native')):
                start = time.perf_counter()
                results[name] = methods[name]()
                times[name].append(time.perf_counter()-start)
            np.testing.assert_allclose(results['shared'], results['native'], atol=2e-11, rtol=0)
            assert signature(state) == before
        traced = {}
        for name, method in methods.items():
            tracemalloc.start()
            try:
                method()
                traced[name] = tracemalloc.get_traced_memory()[1]
            finally:
                tracemalloc.stop()
        start = time.perf_counter()
        estimate = mps_memory.product_matrix_elements_requirements(
            state, model.H_MPO, state, terms, runtime_bytes=0)
        planning = time.perf_counter()-start
        yield {'case': relative, 'shape': shape, 'sites': length, 'population': population,
               'bond': max(state.chi), 'requested_bond': cap, 'times': times,
               'speedup': statistics.median(times['native'])/statistics.median(times['shared']),
               'maximum_difference': float(np.max(abs(np.array(results['native'])-results['shared']))),
               'traced_bytes': traced, 'estimate': estimate, 'planning_seconds': planning}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=('210', '104', '103'))
    parser.add_argument('output', type=Path)
    parser.add_argument('--bonds', type=int, nargs='+', default=[32, 128, 512])
    parser.add_argument('--repeats', type=int, default=3)
    args = parser.parse_args()
    with args.output.open('x') as output:
        for row in run(args.case, args.bonds, args.repeats):
            output.write(json.dumps(row)+'\n')
            output.flush()
            print(json.dumps(row), flush=True)
