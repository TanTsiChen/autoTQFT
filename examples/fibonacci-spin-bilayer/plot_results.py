#!/usr/bin/env python3
"""Plot retained finite energies and the conditional overlap comparison."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from inspect_results import load

case = Path(__file__).resolve().parent
states = load('evidence/0020/finite_H_results.json')['states']
states = sorted((s for s in states if s['M'] == 0), key=lambda s: s['E'])
ground = states[0]['E']
overlap = load('evidence/0021/two_cut_overlap_analysis.json')
branch = next(b for b in overlap['phase_fixed_branches']
              if b['anchor_row'] == 0 and b['anchor_column'] == 0)
matrix = np.array(branch['matrix'])
phi = (1 + np.sqrt(5)) / 2
target = np.array([[1, phi], [phi, -1]]) / np.sqrt(1 + phi**2)

plt.rcParams.update({'font.size': 11})
fig, axes = plt.subplots(1, 3, figsize=(12, 4.4), gridspec_kw={'width_ratios': [1.3, 1, 1]})
for state in states:
    k = tuple(state['momentum'])
    x = {(0, 0): 0, (1, 0): 1, (1, 1): 2}[k]
    color = '#2563a6' if state['S_nearest'] == 0 else '#bb6814'
    axes[0].hlines(state['E'] - ground, x - .24, x + .24, color=color, lw=2)
axes[0].set(xticks=[0, 1, 2], xticklabels=['00', 'axis', 'diagonal'],
            xlabel='Momentum-star representative', ylabel='Energy above lowest / J_ref',
            ylim=(-.016, .42), title='Full 3×3 H, λ=1')
axes[0].plot([], [], color='#2563a6', label='total spin 0')
axes[0].plot([], [], color='#bb6814', label='total spin 1')
axes[0].legend(frameon=False, fontsize=9, loc='upper left')
axes[0].spines[['top', 'right']].set_visible(False)
for ax, data, title, labels in [
    (axes[1], matrix.real, 'Measured overlap: Re X₀₀', ['0', '1']),
    (axes[2], target, 'Theoretical Fibonacci S', ['1', 'τ']),
]:
    ax.imshow(data, cmap='RdBu_r', vmin=-1, vmax=1)
    ax.set(xticks=[0, 1], yticks=[0, 1], xticklabels=labels, yticklabels=labels, title=title)
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f'{data[i,j]:.6f}', ha='center', va='center', color='white', fontsize=12)
axes[1].set_xlabel('row-cut ket; phase anchor (0,0)')
axes[1].set_ylabel('column-cut bra')
axes[2].set_xlabel('theory labels; not measured assignments')
fig.suptitle('Plaquette-coupled spin-(3/2, 1/2) bilayer', fontsize=15)
fig.text(.5, .025, 'Finite nonorthogonal candidate frames; no polar repair. '
         'Same-cut overlap ≈ 0.02542. Max |Im X₀₀| < 3.6×10⁻⁹.', ha='center', fontsize=10)
fig.tight_layout(rect=(0, .08, 1, .93))
(case/'figures').mkdir(exist_ok=True)
fig.savefig(case/'figures/finite-results.png', dpi=160, metadata={'Software': 'Matplotlib'})
plt.close(fig)
