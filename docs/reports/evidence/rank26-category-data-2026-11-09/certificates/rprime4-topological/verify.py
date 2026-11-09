"""Replay the full UFC, centre, bosonic factor and fermionic extension chain.

Requires only Python 3.12+ and python-flint. No network or repository checkout
is used. The categorical theorems are listed in certificate.md, not claimed
as proof-assistant formalizations. A saved PASS record is never an input.
"""
from pathlib import Path
import argparse
import json
import lzma
import platform
import resource
import subprocess
import sys
import tempfile
import time

import flint
from ufc.verify import require, CertificateError, parse, sha
from centre import Tube

BASE = Path(__file__).resolve().parent


def read_data(name):
    raw = (BASE/'data'/name).read_bytes()
    return lzma.decompress(raw) if name.endswith('.xz') else raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='write a fresh receipt; otherwise print it')
    parser.add_argument('--negative-controls', action='store_true', help='also reject damaged witnesses')
    args = parser.parse_args()
    start = time.perf_counter()
    manifest_raw = (BASE/'manifest.json').read_bytes()
    manifest = parse(manifest_raw)
    require(manifest['schema'] == 'rprime4-topological-certificate@v1', 'unknown manifest schema')
    for name,expected in manifest['files'].items():
        p = BASE/name
        require(not Path(name).is_absolute() and p.resolve().is_relative_to(BASE), 'unsafe manifest path')
        require(sha(p.read_bytes()) == expected, 'file hash mismatch: '+name)
    provenance = parse((BASE/'provenance.json').read_bytes())
    require(sha((BASE/'ufc/manifest.json').read_bytes()) == provenance['parent_manifest_sha256'],
            'changed parent manifest')
    # Invoke the entire parent proof now; no previously written receipt is
    # accepted. It checks every pentagon, duality and positive metric.
    with tempfile.TemporaryDirectory(prefix='rprime4-ufc-replay-') as tmp:
        receipt = Path(tmp)/'fresh.json'
        cmd = [sys.executable]
        if sys.flags.optimize:
            cmd.append('-O')
        cmd += [str(BASE/'ufc/verify.py'), '--output', str(receipt)]
        if args.negative_controls:
            cmd.append('--negative-controls')
        subprocess.run(cmd, check=True)
        parent = parse(receipt.read_bytes())
    raw = lzma.decompress((BASE/'ufc/category.spec.json.xz').read_bytes())
    digest = sha(raw)
    require(parent['status'] == 'EXACT_UNITARY_FUSION_CATEGORY_CERTIFICATE_PASSED' and
            parent['category_sha256'] == digest == manifest['category_uncompressed_sha256'], 'parent proof binding')
    require(parent['manifest_sha256'] == provenance['parent_manifest_sha256'], 'parent replay binding')
    records = {name: parse(read_data(name)) for name in (
        'central-lifts.json','kernel.json.xz','rank-minor.json','splitting.json.xz',
        'spectrum.json','modular.json.xz','fusion.json.xz')}
    require(all(r['input_sha256'] == digest for r in records.values()), 'mixed category inputs')
    for name,source in provenance['witness_sources'].items():
        require(sha(read_data(name)) == source['payload_sha256'], 'witness payload provenance: '+name)
    modular,fusion = records['modular.json.xz'],records['fusion.json.xz']
    require(modular['kernel_sha256'] == sha(read_data('kernel.json.xz')), 'modular/kernel binding')
    require(modular['spectrum_sha256'] == sha(read_data('spectrum.json')), 'modular/spectrum binding')
    require(fusion['modular_data_sha256'] == sha(read_data('modular.json.xz')), 'fusion/modular binding')
    tube = Tube(parse(raw))
    print('All 400 inverse associators rebuilt; checking central lifts', flush=True)
    gamma,lifts = tube.central_lifts(records['central-lifts.json'],args.negative_controls)
    kernel = tube.kernel(records['kernel.json.xz'],records['splitting.json.xz'],
                         records['rank-minor.json'],args.negative_controls)
    print('Centre rank 52 established from NF; checking primitive objects and sectors', flush=True)
    spectrum = tube.split_and_spectrum(records['splitting.json.xz'],records['spectrum.json'],gamma,args.negative_controls)
    print('All 52 objects, twists and restrictions checked; sector ranks 26 and 16', flush=True)
    modular_checks = tube.modular(records['splitting.json.xz'],modular,args.negative_controls)
    print('Full NF-to-S bridge and modular relations checked', flush=True)
    structure = tube.fusion_and_structure(fusion,args.negative_controls)
    print('All fusion coefficients, prime factor and non-split fermionic extension checked', flush=True)
    # Read external candidate data only after construction and all physical
    # category checks have succeeded.
    comparison = parse(read_data('prior-comparison.json'))
    require(comparison['input_sha256'] == digest and
            comparison['modular_data_sha256'] == sha(read_data('modular.json.xz')) and
            comparison['fusion_rules_sha256'] == sha(read_data('fusion.json.xz')) and
            comparison['reference_sha256'] == sha(read_data('prior-candidate.json.xz')), 'prior-comparison binding')
    prior = tube.prior_comparison(parse(read_data('prior-candidate.json.xz')),comparison)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform == 'darwin' else 1024)
    result = {
        'status': 'EXACT_TOPOLOGICAL_CATEGORY_CHAIN_PASSED',
        'manifest_sha256': sha(manifest_raw), 'category_sha256': digest,
        'environment': {'python': platform.python_version(), 'python_flint': flint.__version__,
                        'optimization_level': sys.flags.optimize},
        'parent_UFC': parent, 'central_lifts': lifts, 'centre_kernel': kernel,
        'centre_objects': spectrum, 'modular_data': modular_checks,
        'fusion_and_structure': structure, 'prior_data_comparison': prior,
        'negative_controls_enabled': args.negative_controls,
        'theorem_dependencies': 'certificate.md, Section 9; supplied as mathematical dependencies, not re-proved by this program',
        'conclusions': {'unitary_categorification_Rprime4': True,
                        'rank52_UMTC_from_unitary_centre': True,
                        'semion_times_rank26_UMTC': True,
                        'rank26_UMTC_prime': True,
                        'rank16_super_modular_non_split': True,
                        'specified_minimal_modular_extension': 'B, with distinguished fermion h',
                        'fermionic_theory_scope': 'spin modular pair (B,h), with local sector F=h-centralizer in B'},
        'limits': {'full_derived_FR_tables': False, 'explicit_spin_surface_state_spaces': False,
                   'microscopic_model_or_numerical_phase_claim': False,
                   'braided_equivalence_to_an_existing_category_proved': False,
                   'novelty_machine_proved': False, 'Lean_formalization': False,
                   'external_mathematical_review': False},
        'elapsed_seconds': time.perf_counter()-start,
        'centre_peak_rss_bytes': peak, 'largest_measured_process_rss_bytes': max(peak,parent['peak_rss_bytes'])}
    output = json.dumps(result,indent=2)+'\n'
    if args.output:
        args.output.write_text(output)
        print('Full category chain passed; fresh receipt: '+str(args.output),flush=True)
    else:
        print(output,flush=True)


if __name__ == '__main__':
    try:
        main()
    except (CertificateError,subprocess.CalledProcessError) as error:
        print('CERTIFICATE REJECTED: '+str(error),file=sys.stderr)
        sys.exit(1)
