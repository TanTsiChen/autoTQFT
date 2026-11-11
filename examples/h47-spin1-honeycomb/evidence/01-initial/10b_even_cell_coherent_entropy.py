# Revised adapter: geometry scalar arguments use the documented expression AST,
# not SymPy objects. The original failed before any entropy search or new output.
from pathlib import Path
source=Path('10_even_cell_coherent_entropy.py').read_text()
source=source.replace('g.torus_band(normal,width=width,offset=offset)', "g.torus_band(normal,width={'rational':[int(width.p),int(width.q)]},offset={'rational':[int(offset.p),int(offset.q)]})")
exec(compile(source,'10_even_cell_coherent_entropy.py','exec'))
