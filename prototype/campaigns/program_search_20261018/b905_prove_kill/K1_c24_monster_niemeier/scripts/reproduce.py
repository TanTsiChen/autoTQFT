"""Reproduce the final mathematical certificates; no installs or input writes.

Run in instrMCPdev. --reuse-witness retains the previously completed
32,768-element Monster witness calculation after validating its saved result.
"""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--reuse-witness',action='store_true')
    args=parser.parse_args()
    assert os.environ.get('CONDA_DEFAULT_ENV')=='instrMCPdev','Activate instrMCPdev first.'
    steps=[]
    def run(command,name):
        start=time.monotonic()
        with (ROOT/'results'/f'{name}.log').open('w') as out:
            subprocess.run(command,cwd=ROOT,stdout=out,stderr=subprocess.STDOUT,check=True)
        if command[0]=='zsh':
            log=(ROOT/'results'/f'{name}.log').read_text()
            assert not any(line.startswith(('Error,','Syntax error:','Error:')) for line in log.splitlines()), log
        steps.append(dict(command=command,seconds=time.monotonic()-start,passed=True))
        print(name,'passed',flush=True)
    def py(name,*extra):run([sys.executable,'scripts/'+name+'.py',*extra],name)
    def gap(name):run(['zsh','scripts/run_gap.sh','scripts/'+name+'.g'],name)
    for name in ('audit_anomaly','audit_e8','audit_e6','export_mathieu'):py(name)
    gap('mathieu_export');py('mathieu_analyze');gap('mathieu_verify')
    py('monster_sign_bound');py('conway_cocycles')
    py('prepare_mathieu_fusion');gap('mathieu_fusion')
    py('prepare_conway_scan')
    run(['clang++','-O3','-std=c++17','scripts/conway_scan.cpp','-o','scripts/conway_scan'],'compile_scanner')
    run(['scripts/conway_scan','results/conway_scan_input.txt','results/conway_scan.json'],'conway_scan')
    py('verify_sylow_model');py('verify_conway_scan')
    run([sys.executable,'scripts/prepare_conway_scan.py','--sylow-classes'],'prepare_conway_sylow_scan')
    run(['scripts/conway_scan','results/conway_sylow_scan_input.txt','results/conway_sylow_scan.json'],'conway_sylow_scan')
    py('a1_golay')
    if not args.reuse_witness:py('monster_witness')
    else:
        w=json.loads((ROOT/'results/monster_rank15.json').read_text())
        assert w['rank']==15 and w['all_products_distinct']==32768 and w['all_products_square_to_one']
    py('verify_results')
    (ROOT/'results/reproduction.json').write_text(json.dumps(dict(complete=True,steps=steps,reused_witness=args.reuse_witness),indent=2)+'\n')

if __name__=='__main__':main()
