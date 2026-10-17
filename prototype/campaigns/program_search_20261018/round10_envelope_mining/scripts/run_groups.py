"""Resume the missing GAP corpus; preserve every fully completed group.

Invoke with python scripts/run_groups.py --gap /path/to/gap in instrMCPdev.
The side files are append-only during a run; a rerun removes only incomplete
groups, archiving their rows before recalculating that group.
"""
import argparse, json, pathlib, subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--gap', default='<path-to-gap>')
    args = parser.parse_args()
    path = ROOT/'results/groups_completed.ids'
    done = set(path.read_text().splitlines()) if path.exists() else set()
    for name in ['groups', 'walls', 'condensations']:
        target = ROOT/'results'/f'{name}.jsonl'
        if not target.exists():
            continue
        keep, incomplete = [], []
        for line in target.read_text().splitlines():
            row = json.loads(line)
            (keep if row.get('group_id', row.get('parent')) in done else incomplete).append(line)
        if incomplete:
            with (ROOT/'results'/f'{name}_incomplete.jsonl').open('a') as f:
                f.write('\n'.join(incomplete)+'\n')
            target.write_text('\n'.join(keep)+ ('\n' if keep else ''))
    driver = ROOT/'results/groups_resume.g'
    driver.write_text('B10Done:='+json.dumps(sorted(done))+';;\nRead("scripts/groups.g");\n')
    subprocess.run([args.gap, '-q', '-A', '--quitonbreak', '--systemfile',
                    'scripts/gap_system.g', str(driver)], cwd=ROOT, check=True)

if __name__ == '__main__':
    main()
