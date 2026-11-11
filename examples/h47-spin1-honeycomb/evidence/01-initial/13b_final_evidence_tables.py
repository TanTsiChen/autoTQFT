# Naming-only correction before first execution of the final tables.
from pathlib import Path
source=Path('13_final_evidence_tables.py').read_text().replace("'N':r['source_columns'][0]['source']", "'state_source':r['source_columns'][0]['source']")
exec(compile(source,'13_final_evidence_tables.py','exec'))
