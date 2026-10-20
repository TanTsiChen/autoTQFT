"""Replay the complete round-12 certificates and rebuild their current ledger."""
from pathlib import Path
import argparse
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    parser = argparse.ArgumentParser()
    parser.add_argument('--reuse-phase-replays', action='store_true',
                        help='Check hashes of existing successful phase replays instead of repeating them.')
    args = parser.parse_args()
    commands = []
    for family in ('rank19', 'parent37'):
        cmd = ['round12_d9_phases.py', '--family', family, '--verify']
        if not args.reuse_phase_replays: cmd.append('--replay')
        commands.append(cmd)
    commands += [['verify_round12_d9_general_phase.py'], ['verify_round12_d9_rank19.py'],
                 ['verify_round12_d9_parent37.py'], ['verify_round12_d9_parent58.py'],
                 ['verify_round12_d9_sign_transfer.py'], ['verify_round12_d9_parent1_support.py'],
                 ['round12_d9_frame_kernel.py'],
                 ['verify_round12_d9_frame_kernel.py'], ['round12_d9_catalog.py']]
    for cmd in commands:
        subprocess.run([sys.executable, str(ROOT/'scripts'/cmd[0])]+cmd[1:], check=True)


if __name__ == '__main__':
    main()
