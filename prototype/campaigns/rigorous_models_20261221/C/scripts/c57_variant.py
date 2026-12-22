"""Pass a separate instruction to the independent equations, not to the package."""
import budget
import runpy
runpy.run_path('scripts/c57_independent.py',init_globals={'opposite_extension':True})
