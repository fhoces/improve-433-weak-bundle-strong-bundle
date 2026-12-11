"""Solve the model on the Figure 4 benchmark (caption, PAPER lines 1147 to 1148) and write the four
panels as indices (m = 0 is 100), plus a drawing. Switch --footnote runs the footnote-3 reading
(eta = 0.85, muH = 1 + 0.2m, the rest as in Figures 1 to 3) as a diagnostic.
Usage: python3 code/figure4.py out/ [--footnote]"""
import sys, os, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import model as M

out = sys.argv[1]
foot = '--footnote' in sys.argv
if foot:
    p = M.fig4_params(muA=lambda m: 1.5 + 1.5 * m, eps=0.8, Ubar=0.60)
    tag = 'footnote'
else:
    p = M.fig4_params()
    tag = 'caption'
ms = np.linspace(0, 3, 80)              # the drawing has 80 equally spaced points from 0 to 3
TYPE = (0.8, 0.8)                       # Panel C fixed type
rows = []
for c, name in ((0.05, 'weak'), (0.80, 'strong')):
    base = None
    for k, m in enumerate(ms):
        r = M.equilibrium(p, m, c)
        earn = M.chosen_earnings(p, r['P'], *TYPE, m, c, outside=True)
        earn_in = M.chosen_earnings(p, r['P'], *TYPE, m, c, outside=False)
        v = dict(A=r['N'], B=r['Wpop'], C=earn, D=r['Y'])
        if base is None:
            base = dict(v)
        for panel in 'ABCD':
            rows.append((panel, name, k, m, 100 * v[panel] / base[panel], v[panel]))
        rows.append(('C_inside', name, k, m, None, earn_in))
        rows.append(('NH_share', name, k, m, None, r['NH'] / r['N'] if r['N'] else float('nan')))
with open(os.path.join(out, f'fig4_ours_{tag}.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['panel', 'bundle', 'point', 'm', 'index', 'level'])
    for r in rows:
        w.writerow([r[0], r[1], r[2], f'{r[3]:.6f}', '' if r[4] is None else f'{r[4]:.6f}', f'{r[5]:.10g}'])

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(2, 2, figsize=(9, 7))
    titles = dict(A='A. Total human employment', B='B. Population labor income',
                  C='C. Fixed-type earnings, s = (0.8, 0.8)', D='D. Aggregate output')
    for ax, panel in zip(axs.flat, 'ABCD'):
        for name, st in (('weak', '-'), ('strong', '--')):
            xs = [r[3] for r in rows if r[0] == panel and r[1] == name]
            ys = [r[4] for r in rows if r[0] == panel and r[1] == name]
            ax.plot(xs, ys, st, label=f'{name} bundle')
        ax.set_title(titles[panel], fontsize=9); ax.set_xlabel('m'); ax.legend(fontsize=7)
    fig.suptitle(f'Our solution of the Figure 4 benchmark ({tag} reading)', fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(out, f'fig4_ours_{tag}.png'), dpi=110)
except ImportError:
    pass
print('written', tag)
