"""Recompute small derived tables from the retained H47 numerical records.

No eigensolve, wavefunction contraction, network access or expert data is used.
The three-cut formula is the repository's ordinary small-matrix operation.
"""
import argparse
import csv
import io
import json
from pathlib import Path

import numpy as np

from autotqft.numerical.modular import s_from_three_cuts

ROOT = Path(__file__).resolve().parent


def read(relative):
    return json.loads((ROOT / relative).read_text())


def matrix(value):
    return np.array([[complex(z['real'], z['imag']) for z in row]
                     for row in value], dtype=np.complex128)


def complex_json(value):
    return [[{'real': float(z.real), 'imag': float(z.imag)} for z in row]
            for row in value]


def replay_three_cuts():
    records, checks = {}, {}
    for file in [
        '01-initial/entropy32_43/three_cut_branches.json',
        '02-compact24/compact12_entropy/three_cut_branches.json',
        '02-compact24/compact12_entropy/thin_three_cut_branches.json',
    ]:
        record = read('evidence/' + file)
        errors = []
        for branch in record['branches']:
            replay = s_from_three_cuts(*(matrix(branch[k]) for k in ['raw_X21', 'raw_X23', 'raw_X31']))['S']
            stored = matrix(branch['extraction']['S'])
            errors.append(float(np.max(np.abs(replay - stored))))
            if not np.allclose(replay, stored, atol=1e-12, rtol=0):
                raise ValueError('Three-cut replay differs from the retained result: ' + file)
        records[file] = record
        checks[file] = dict(source='evidence/' + file, replayed_branches=len(errors),
                            max_replay_error=max(errors, default=None))
    return records, checks


def summarize():
    initial = read('evidence/01-initial/final_evidence_tables.json')
    field = read('evidence/01-initial/torus43_global_field.json')
    window = next(x for x in initial['neutral_windows']
                  if x['instance'] == 'torus43' and x['q'] == 2)
    compact = read('evidence/02-compact24/compact12_spectral_assessment.json')
    cw = next(x for x in compact['neutral_windows'] if x['q'] == 2)
    charged = read('evidence/03-charge32/charge_coverage_final_conditional.json')
    gap32 = charged['separations']
    # Read the measured N=5 competitor; do not mix its raw separation with
    # the separately retained 1e-7 allowance-adjusted lower estimate.
    compact_other = min(x['energy_direct_h2p3'] for x in compact['all_charge_comparison']
                        if x['N'] != compact['selected_N'] and x['energy_direct_h2p3'] is not None)
    spectra = [
        dict(geometry='4x3 cells', sites=24, N=6, E0=field['E'],
             splitting=window['width'], neutral_gap=window['same_charge_exterior'],
             unrestricted_gap=window['unrestricted_exterior']),
        dict(geometry='compact 12 cells', sites=24, N=6, E0=compact['selected_E0'],
             splitting=cw['width'], neutral_gap=cw['neutral_exterior_separation'],
             unrestricted_gap=compact_other - compact['selected_E0'] - cw['width']),
        dict(geometry='4x4 cells', sites=32, N=8, E0=charged['N8_pair_energies'][0],
             splitting=gap32['internal_width'], neutral_gap=gap32['neutral_above_pair_top'],
             unrestricted_gap=gap32['N7_above_pair_top']),
    ]
    # Replay coverage includes all three records, independently of which
    # principal branches are selected for the two displayed matrices.
    records, replay_checks = replay_three_cuts()
    matrices = []
    ideal = np.array([[1., 1.], [1., -1.]]) / np.sqrt(2.)
    for label, file in [
        ('4x3 cells', '01-initial/entropy32_43/three_cut_branches.json'),
        ('compact 12 cells', '02-compact24/compact12_entropy/three_cut_branches.json'),
    ]:
        record = records[file]
        # This is the original first branch, not a best fit over hypotheses.
        first = record['branches'][0]
        s = matrix(first['extraction']['S'])
        matrices.append(dict(geometry=label, branch_cut2=first['cut2'],
                             label_flips=first['label_flips_cut123'], S=complex_json(s),
                             raw_unitarity_defect=float(np.linalg.norm(s.conj().T @ s - np.eye(2))),
                             relative_distance_to_semion_benchmark=float(np.linalg.norm(s - ideal) / np.linalg.norm(ideal)),
                             replayed_branches=replay_checks[file]['replayed_branches'],
                             max_replay_error=replay_checks[file]['max_replay_error'],
                             source='evidence/' + file))
    cuts_file = ROOT / 'evidence/04-cuts32/cut_summary.tsv'
    cuts = list(csv.DictReader(io.StringIO(cuts_file.read_text()), delimiter='\t'))
    overlap = read('evidence/04-cuts32/cross_cut_comparisons.json')
    cut_summary = []
    for name in ['strip16', 'strip8', 'termination16', 'diagonal16', 'rotated16']:
        selected = [x for x in cuts if x['cut'] == name]
        self_overlap = next(x for x in overlap['comparisons'] if x['bra_cut'] == x['ket_cut'] == name)
        cut_summary.append(dict(cut=name, minimum_S2=[float(x['S2_nats']) for x in selected],
                                maximum_S2=float(selected[0]['global_S2_max']),
                                same_cut_ray_overlap=self_overlap['abs_overlap'][0][1]))
    return {'model': 'H47 / M129',
            'scope': 'Own finite numerical records; raw conditional S estimates, no expert results or new solves.',
            'energy_units': 't1', 'exterior_gap_origin': 'upper member E1 of the low pair',
            'spectra': spectra, 'conditional_three_cut_S': matrices, 'cuts32': cut_summary,
            'three_cut_replay': {
                'total_branches': sum(x['replayed_branches'] for x in replay_checks.values()),
                'files': list(replay_checks.values()),
            }}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Write the derived JSON to this file instead of stdout.')
    args = parser.parse_args()
    result = json.dumps(summarize(), indent=2, allow_nan=False) + '\n'
    if args.output:
        args.output.write_text(result)
    else:
        print(result, end='')


if __name__ == '__main__':
    main()
