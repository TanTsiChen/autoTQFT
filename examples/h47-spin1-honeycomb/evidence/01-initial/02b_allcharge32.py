from pathlib import Path
s=Path('02_allcharge32.py').read_text().replace('from momentum_study import *','from momentum_study_v2 import *')
exec(compile(s,'02_allcharge32.py[recover columns; expand expects 2D]', 'exec'))
