"""Bounded complete-call comparison against an explicitly selected source tree.

These are represented-state contraction controls, not ground-state studies.
Thread configuration belongs to the invoking environment, before these imports.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import statistics
import sys
import time
import tracemalloc

import numpy as np

from autotqft.lattice import interpret
from autotqft.numerical import hamiltonian, mps_memory, mps_moments
from autotqft.numerical.mps_moments_test import native_ray, signature


def load_baseline(source, name):
    path = source/'prototype/autotqft/numerical'/f'{name}.py'
    spec = importlib.util.spec_from_file_location(name+'_baseline', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def run(source, case, bonds):
    baseline = load_baseline(source, 'mps_moments')
    baseline_memory = load_baseline(source, 'mps_memory')
    # Stress charge blocks at explicit populations. These populations are not
    # claims about the catalogue's research conditions or literature phases.
    relative, shape, population = {
        '210': ('set-2/case-210/model.json', [2, 3], 9),
        '104': ('set-1/case-104/model.json', [3, 3], 6),
        '103': ('set-1/case-103/model.json', [3, 3], 6),
    }[case]
    document = json.loads((Path(__file__).parent/relative).read_text())
    document['instance']['shape'] = shape
    model = interpret(document)
    h = hamiltonian.Hamiltonian(model)
    length = len(h.basis.dimensions)
    charges, target = [[0, 1]]*length, [population]
    action, rows = h.sector(charges, target)
    native, terms = hamiltonian.mpo(model, charges=charges, return_terms=True)
    rng = np.random.default_rng(828)
    ray = np.zeros(2**length, complex)
    ray[rows] = rng.normal(size=len(rows))+1j*rng.normal(size=len(rows))
    ray /= np.linalg.norm(ray)
    complete = native_ray(ray, native.H_MPO.sites, target)
    for cap in bonds:
        state = complete.copy()
        state.compress_svd({'chi_max': cap, 'svd_min': 0., 'trunc_cut': 0.})
        before = signature(state)
        column = state.get_theta(0, length).to_ndarray().reshape(-1)[rows]
        column /= np.linalg.norm(column)
        applied = action@column
        residual = applied-np.vdot(column, applied).real*column
        reference = float(np.vdot(residual, residual).real)
        methods = {'base': baseline, 'shared': mps_moments}
        times, readings = {name: [] for name in methods}, {}
        for repeat in range(3):
            for name in (('base', 'shared') if repeat % 2 == 0 else ('shared', 'base')):
                start = time.perf_counter()
                readings[name] = methods[name].variance(state, native.H_MPO, terms)
                times[name].append(time.perf_counter()-start)
                assert abs(readings[name]['variance']-reference) < 2e-10
                assert signature(state) == before
        allocations = {}
        for name, planner in (('base', baseline_memory), ('shared', mps_memory)):
            start = time.perf_counter()
            estimate = planner.local_variance_requirements(
                state, native.H_MPO, terms, runtime_bytes=0)
            planning = time.perf_counter()-start
            tracemalloc.start()
            try:
                # Serial consumers must release each completed workspace;
                # intervening gc.collect() would hide retained environments.
                for _ in range(3):
                    value = methods[name].variance(state, native.H_MPO, terms)
                    assert abs(value['variance']-reference) < 2e-10
                peak = tracemalloc.get_traced_memory()[1]
            finally:
                tracemalloc.stop()
            assert abs(value['variance']-reference) < 2e-10
            assert signature(state) == before
            assert peak+estimate['resident_bytes'] <= estimate['estimated_peak_bytes']
            allocations[name] = {'traced_peak_bytes': peak, 'estimate': estimate,
                                 'planning_seconds': planning, 'serial_calls': 3}
        yield {'case': relative, 'shape': shape, 'sites': length,
               'population': population, 'bond_limit': cap, 'bond': max(state.chi),
               'mpo_bond': max(native.H_MPO.chi), 'reference_variance': reference,
               'errors': {name: abs(row['variance']-reference) for name, row in readings.items()},
               'base_shared_difference': abs(readings['base']['variance']-readings['shared']['variance']),
               'times': times,
               'speedup': statistics.median(times['base'])/statistics.median(times['shared']),
               'sites_base': readings['base']['contracted_sites'],
               'sites_shared': readings['shared']['contracted_sites'], 'allocations': allocations}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline_source', type=Path)
    parser.add_argument('case', choices=('210', '104', '103'))
    parser.add_argument('output', type=Path)
    parser.add_argument('--bonds', type=int, nargs='+', default=[64, 128, 512])
    args = parser.parse_args()
    rows = []
    for row in run(args.baseline_source, args.case, args.bonds):
        rows.append(row)
        args.output.write_text(json.dumps(rows, indent=2, allow_nan=False)+'\n')
        print(json.dumps({k: v for k, v in row.items() if k != 'allocations'}), flush=True)
