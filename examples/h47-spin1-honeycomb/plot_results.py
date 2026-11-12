"""Plot own H47 retained results; no new solve or expert observations."""
from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

def main():
    results = json.loads((Path(__file__).resolve().parent / 'results.json').read_text())
    figure, axes = plt.subplots(1, 3, figsize=(13, 4.2), constrained_layout=True)
    spectrum = axes[0]
    for i, row in enumerate(results['spectra']):
        for value, color, label in [(0., '#202a44', None),
                                    (row['splitting'], '#b64a27', 'Low pair'),
                                    (row['splitting'] + row['unrestricted_gap'], '#37836a', 'Other charge'),
                                    (row['splitting'] + row['neutral_gap'], '#667dba', 'Neutral exterior')]:
            spectrum.hlines(value, i-.24, i+.24, color=color, lw=2.5,
                            label=label if i == 0 else None)
    spectrum.set(xticks=range(3), xticklabels=['24 sites\n4x3', '24 sites\ncompact', '32 sites\n4x4'],
                 ylabel='Energy above E0 (t1)', title='Isolated low pair')
    spectrum.legend(frameon=False, fontsize=8, loc='center right')
    s = np.array([[complex(z['real'], z['imag']) for z in row]
                  for row in results['conditional_three_cut_S'][0]['S']], dtype=np.complex128)
    for ax, values, title, bound in [(axes[1], s.real, 'Re S: original 24-site branch', .75),
                                     (axes[2], s.imag, 'Im S: original 24-site branch', .01)]:
        im = ax.imshow(values, cmap='RdBu_r', vmin=-bound, vmax=bound)
        for i in range(2):
            for j in range(2):
                ax.text(j, i, f'{values[i,j]:+.6f}', ha='center', va='center', color='white', fontsize=10)
        ax.set(xticks=[0,1], yticks=[0,1], xticklabels=['1','2'], yticklabels=['1','2'], title=title)
        figure.colorbar(im, ax=ax, shrink=.72)
    figure.suptitle('H47 / M129: project-generated finite-size evidence', fontsize=13)
    output = Path(__file__).resolve().parent / 'figures'
    output.mkdir(exist_ok=True)
    figure.savefig(output / 'finite-results.png', dpi=180)
    plt.close(figure)


if __name__ == '__main__':
    main()
