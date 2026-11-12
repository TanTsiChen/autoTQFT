"""Prepare the declared physical questions and previously published probabilities.

This writer proposes a certificate request. The receiver derives the fermion
sector and probabilities independently from the complete category construction.
"""
import argparse
import json
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('readout_claim',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    data=json.loads(args.readout_claim.read_bytes())
    if [row['n'] for row in data['exchanges']] != list(range(25)):
        raise ValueError('expected the complete zero-through-24 exchange table')
    request={'fermionic_structure':{'fermion':30,'ambient_generators':[4],
        'sector_generators':[5], 'sector_labels':[5,6,7,8,12,20,21,22,30,31,32,33,39,45,46,49],
        'check_split':True},
        'fermionic_encoding':{'total_parity':'even','readout':'fusion_charge_mod_local_fermion',
                               'initial_intermediate':21},
        'readout':{'words':[[2]*n for n in range(25)],
            'expected_transition_probabilities':[row['transition_probabilities_exact'] for row in data['exchanges']]}}
    with args.output.open('x') as handle:json.dump(request,handle,indent=2);handle.write('\n')


if __name__=='__main__':main()
