"""Portable locations for this fixed scientific example; no cluster configuration."""
import os
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
OUTPUT = Path(os.environ.get('FIBONACCI_OUTPUT', CASE / 'run-output')).resolve()
SPECTRUM = OUTPUT / 'spectrum'
MES = OUTPUT / 'mes'
COORD_M0 = OUTPUT / 'coordinates-M0'
COORD_M1 = OUTPUT / 'coordinates-M1'
