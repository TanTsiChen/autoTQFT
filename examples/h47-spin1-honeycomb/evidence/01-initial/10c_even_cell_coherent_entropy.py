# Adapter revisions only: exact expression ASTs and actual physical basis IDs.
# Both earlier originals failed during geometry preparation, before entropy searches.
from pathlib import Path
source=Path('10_even_cell_coherent_entropy.py').read_text()
source=source.replace('g.torus_band(normal,width=width,offset=offset)', "g.torus_band(normal,width={'rational':[int(width.p),int(width.q)]},offset={'rational':[int(offset.p),int(offset.q)]})")
source=source.replace("'A'",'g.factors[0][1]').replace("'B'",'g.factors[1][1]')
exec(compile(source,'10_even_cell_coherent_entropy.py','exec'))
