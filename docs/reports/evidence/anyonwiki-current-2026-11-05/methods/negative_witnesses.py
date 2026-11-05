from pathlib import Path
import json,os,subprocess,sys
root=Path(__file__).resolve().parents[1]
base=root/'base-snapshot'
env=dict(os.environ,ANYONWIKI_BASE_RUN=str(base),ANYONWIKI_RECHECK_RUN=str(root))
subprocess.run([sys.executable,str(root/'sources/snapshot_base.py')],env=env,check=True)
(root/'results.json').write_bytes((base/'results.json').read_bytes())
subprocess.run([sys.executable,str(root/'sources/decimal_residuals.py')],env=env,check=True)
