"""Replay the coupled Fibonacci 3 x 4 receipts from their immutable run snapshots."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys


def verify(run,previous,threads,final_only=False):
    if threads<1:raise ValueError('positive thread count required')
    run=run.resolve();previous=previous.resolve()
    env=os.environ.copy()
    env.update(PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(run/'source'),OPENBLAS_NUM_THREADS=str(threads),
               VECLIB_MAXIMUM_THREADS=str(threads),OMP_NUM_THREADS=str(threads))
    for name in ('source.sha256','coupled-source.sha256'):
        root=(run/'source') if name=='source.sha256' else run
        for row in (run/name).read_text().splitlines():
            digest,path=row.split(None,1)
            if sha256((root/path).read_bytes()).hexdigest()!=digest:raise ValueError('different replay source '+path)
    def call(script,*args):
        subprocess.run([sys.executable,'-B',script,*map(str,args)],cwd=run,env=env,check=True)
    prev=previous
    if not final_only:
        call('character-retry/character_deficit.py','verify','fine-retry',prev,'--threshold=-7.90')
        call('sector-replay-source/sector_moments.py','verify','spectral-count','fine-retry/receipt.json')
        call('band-source/singlet_band.py','verify','band','spectral-count')
        call('phase-source/spin_deficit.py','verify','phase',prev,'fine-retry/receipt.json')
        call('inclusions-source/spin_inclusion.py','verify','ritz',prev,'phase/receipt.json','spectral-count/receipt.json')
        core=['spectral-count/receipt.json','band/receipt.json',prev,'--spin-count','ritz/receipt.json']
        call('spin-schur-source/sector_schur.py','verify','ritz-blocks',*core)
        call('spin-schur-source/triplet_schur.py','verify','ritz-triplet','ritz-blocks/receipt.json',*core)
        call('spin-schur-source/resolvent_singlet.py','verify','ritz-resolvent','ritz-triplet/receipt.json','ritz-blocks/receipt.json',*core)
        call('projected-inverse-source/physical_reference_space.py','verify','projected-inverse','ritz-resolvent/receipt.json',
             'spectral-count/receipt.json','ritz','band/receipt.json',prev)
        args=['ritz-triplet/receipt.json','band/receipt.json','ritz/receipt.json',prev/'interlayer-pairs/receipt.json']
        call('final-triplet-source/transfer_triplets.py','verify','final-transfer','projected-inverse/receipt.json',*args)
        call('focused-source/spin_deficit.py','verify','focused',prev,'fine-retry/receipt.json','--threshold=-7.40','--momentum=00')
        call('focused-ritz-source/sector_krylov_count.py','verify','focused-ritz','ritz/receipt.json',
             '--focused','focused/receipt.json','--seed','broad')
        call('selected-transfer-source/transfer_triplets.py','verify','focused-transfer','final-transfer/receipt.json',*args,
             '--selective-count','focused-ritz/receipt.json')
    prior='focused-transfer/receipt.json'
    for tag in ('00','02'):
        call('singlet-final-source/physical_reference_space.py','verify',f'singlet-{tag}',prior,
             'spectral-count/receipt.json','ritz','band/receipt.json',prev,'--focused','focused/receipt.json',
             '--momentum',tag,'--all-b-singlets','--selective','focused-ritz/receipt.json')
        prior=f'singlet-{tag}/full-B/receipt.json'
    suffix=['ritz/receipt.json','spectral-count','focused/receipt.json','band/receipt.json',prev/'interlayer-pairs/receipt.json']
    call('opposite-pair-source/opposite_singlet.py','verify','opposite-pair',prior,*suffix)
    call('extension-source/singlet_extension.py','verify','extension','opposite-pair/receipt.json',*suffix)
    call('final-norm-source/physical_reference_space.py','verify','final-norm','extension/receipt.json',
         'spectral-count/receipt.json','ritz','band/receipt.json',prev,'--focused','focused/receipt.json',
         '--momentum','00','--all-b-singlets','--selective','focused-ritz/receipt.json')
    prior='final-norm/full-B/receipt.json'
    call('transfer-source/fourier_trial.py','verify','transfer',prev/'commutator-orbits-upper')
    lower=json.loads((run/prior).read_bytes());upper=json.loads((run/'transfer/receipt.json').read_bytes())
    if any(lower[k]!=upper[k] for k in ('model','conditions','shape','units','scope')):
        raise ValueError('mismatched physical energy interval')
    lo=Fraction(lower['lower']);hi=Fraction(upper['upper'])
    if lo>hi or set(lower['sectors'])!={f'{x}{y}:{s}' for x in range(3) for y in range(4) for s in range(25)}:
        raise ValueError('incomplete physical interval')
    print('total energy lower',float(lo),'upper',float(hi),'width',float(hi-lo),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('run',type=Path);p.add_argument('previous',type=Path)
    p.add_argument('--threads',type=int,default=6)
    p.add_argument('--final-only',action='store_true',help='reuse the previously replayed reference and sector base')
    a=p.parse_args();verify(a.run,a.previous,a.threads,a.final_only)
