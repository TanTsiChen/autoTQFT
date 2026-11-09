#!/usr/bin/env python3
"""Explicit, separate stages for reproducing the fixed lambda=1, 3x3 experiment.

The coordinates, solve, measure and mes stages are substantial computations.
Run them through the repository's shared executor in a qualified environment.
This script supplies no scheduler, credentials, topology verdict or size scan.
"""
import argparse
import json
from pathlib import Path
import runpy
import shutil
import sys

CASE = Path(__file__).resolve().parent
sys.path.insert(0, str(CASE / 'methods'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='stage', required=True)
    sub.add_parser('model-check', help='bounded local-operator and geometry checks')
    coordinates = sub.add_parser('coordinates', help='heavy: create one complete magnetization support and maps')
    coordinates.add_argument('M', type=int, choices=[0, 1])
    for stage in ['solve', 'measure']:
        command = sub.add_parser(stage, help='heavy: one retained symmetry block')
        command.add_argument('M', type=int, choices=[0, 1])
        command.add_argument('momentum', choices=['00', '10', '11'])
    sub.add_parser('mes', help='heavy: two-cut contractions and entropy search on the new saved pair')
    sub.add_parser('landscape', help='small-array postprocessing of completed MES contractions')
    args = parser.parse_args()

    from case_paths import COORD_M0, COORD_M1, MES, SPECTRUM
    import bilinear_common as common
    import numpy as np

    if args.stage == 'model-check':
        _, _, _, _, _, _, audit = common.prepare()
        print(json.dumps({k: audit[k] for k in [
            'instance', 'physical_conditions', 'full_dimension',
            'Cartesian_occurrences', 'validation', 'exact_complete_occurrence_symmetries'
        ]}, indent=2))
        return

    if args.stage == 'coordinates':
        _, _, hamiltonian, _, _, _, _ = common.prepare()
        charges = [list(range(d - 1, -d, -2)) for d in common.DIMS]
        space = hamiltonian.translations([0, 1], charges=charges, target=[2 * args.M])
        directory = COORD_M0 if args.M == 0 else COORD_M1
        directory.mkdir(parents=True, exist_ok=True)
        np.save(directory / f'M{args.M}_indices.npy', space.indices)
        for code, momentum in [('00', (0, 0)), ('10', (1, 0)), ('11', (1, 1))]:
            native, coordinate = space.sector(momentum)
            prefix = '' if args.M == 0 else 'M1_'
            np.savez(directory / f'{prefix}k{code}_coordinates.npz',
                     columns=coordinate.columns, amplitudes=coordinate.amplitudes,
                     representatives=coordinate.representatives, sizes=coordinate.sizes,
                     momenta=np.array(momentum, dtype=np.int64))
            print(json.dumps({'M': args.M, 'momentum': momentum,
                              'dimension': len(coordinate.sizes)}), flush=True)
            del native, coordinate
        return

    if args.stage in ['solve', 'measure']:
        SPECTRUM.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(CASE / 'model.json', SPECTRUM / 'model_lambda1_3x3.json')
        label = f'M{args.M}_k{args.momentum}'
        if args.stage == 'solve':
            count = 6 if args.M == 0 else 2
            seed = (200020 if args.M == 0 else 210020) + int(args.momentum)
            common.solve(args.M, args.momentum, count, label, seed)
        else:
            from measure_states import measure
            measure(args.M, args.momentum, label)
        return

    if args.stage == 'mes':
        from autotqft.lattice import interpret
        from autotqft.numerical.basis import ProductBasis
        MES.mkdir(parents=True, exist_ok=True)
        spectrum = json.loads((SPECTRUM / 'M0_k00_spectrum.json').read_text())
        measurements = json.loads((SPECTRUM / 'M0_k00_measurements.json').read_text())
        if len(spectrum['energies']) < 2:
            raise ValueError('This two-state measurement needs two returned states; inspect the solve first.')
        basis = ProductBasis.from_model(interpret(json.loads((CASE / 'model.json').read_text())))
        audit = {
            'basis': basis.record(), 'selected_columns': [0, 1],
            'source_energies': spectrum['energies'][:2],
            'source_H_residuals': spectrum['diagnostic']['absolute_residual_norms'][:2],
            'original_spectrum_coverage': spectrum['coverage'],
            'source_gram': [row[:2] for row in measurements['gram'][:2]],
            'recorded_C4': {key: ([row[:2] for row in value[:2]] if key == 'matrix' else value[:2])
                            for key, value in measurements['C4'].items()},
            'manifest': [{'path': str(path)} for path in [
                SPECTRUM / 'M0_k00_vectors.npy', SPECTRUM / 'M0_k00_energies.npy',
                COORD_M0 / 'M0_indices.npy', COORD_M0 / 'k00_coordinates.npz']],
            'scope': 'New reproduction inputs; not the original experiment receipt.'
        }
        (MES / 'saved_input_audit.json').write_text(json.dumps(audit, indent=2) + '\n')
        shutil.copyfile(CASE / 'evidence/0021/cut_geometry.json', MES / 'cut_geometry.json')
        runpy.run_path(str(CASE / 'methods/contract_two_cuts.py'), run_name='__main__')
        return

    for filename in ['analyze_two_cuts.py', 'summarize_observations.py']:
        runpy.run_path(str(CASE / 'methods' / filename), run_name='__main__')


if __name__ == '__main__':
    main()
