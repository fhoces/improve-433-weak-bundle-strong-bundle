"""Compare our solution with the paper: the printed numbers of the Figure 4 caption, every drawn point of
Figure 4 (read from the PDF vector drawing), the strong-bundle kink, and the Figure 1 cutoffs.
Thresholds fixed before the first comparison run:
  main output (L2): weak-bundle employment decline at m = 3 rounds to 7 percent (6.5 to 7.5),
                    or the index is within 4 percent of 93 (89.28 to 96.72);
  drawn curves:     agree when the largest gap over the 80 points is below 0.05 index points;
  Figure 1 curves:  agree when the largest gap is below 0.002 in c.
Usage: python3 code/compare.py out/"""
import sys, os, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.optimize import brentq
import model as M

out = sys.argv[1]


def load(fn, keyf):
    d = {}
    with open(fn) as f:
        for r in csv.DictReader(f):
            d.setdefault(keyf(r), []).append(r)
    return d


drawn = load(os.path.join(out, 'fig4_drawn.csv'), lambda r: (r['panel'], r['bundle']))
lines = []
w = lines.append
w('Checks of row 433 (Garicano, Li and Wu, Weak Bundle, Strong Bundle), our code against the paper')
w('Thresholds fixed before the first comparison run (see code/compare.py header).')
for tag in ('caption', 'footnote'):
    ours = load(os.path.join(out, f'fig4_ours_{tag}.csv'), lambda r: (r['panel'], r['bundle']))
    get = lambda panel, b: np.array([float(r['index']) for r in ours[(panel, b)]])
    w('')
    w(f'=== Figure 4, {tag} reading' + (' (PRIMARY, decides the level)' if tag == 'caption' else ' (diagnostic only)'))
    A = get('A', 'weak')[-1]
    dec = 100 - A
    ok_round = 6.5 <= dec < 7.5
    ok_band = abs(A - 93) <= 0.04 * 93
    w(f'MAIN OUTPUT weak-bundle employment, m = 0 to 3: paper "by 7%" (index 93); ours index {A:.3f}, decline {dec:.3f} percent; '
      f'rounds to 7: {"yes" if ok_round else "no"}; within 4 percent of 93: {"yes" if ok_band else "no"}; '
      f'verdict {"MATCH" if (ok_round or ok_band) else "MISS"}')
    B = get('B', 'weak')[-1]
    w(f'weak-bundle population labour income: paper "by 12%" (index 88); ours {B:.3f}, decline {100 - B:.3f} percent; '
      f'rounds to 12: {"yes" if 11.5 <= 100 - B < 12.5 else "no"}; within 4 percent of 88: {"yes" if abs(B - 88) <= 0.04 * 88 else "no"}')
    D = get('D', 'weak')[-1]
    w(f'weak-bundle output: paper "up by over 100%"; ours index {D:.3f} (+{D - 100:.1f} percent): {"agrees" if D > 200 else "disagrees"}')
    sA = get('A', 'strong')
    w(f'strong-bundle employment: paper "essentially unchanged"; ours range {sA.min():.4f} to {sA.max():.4f}')
    # kink of the strong bundle: c upper(m) = 0.80 (Corollary 1; does not depend on demand)
    p = M.fig4_params() if tag == 'caption' else M.fig4_params(muA=lambda m: 1.5 + 1.5 * m, eps=0.8, Ubar=0.60)
    f = lambda m: M.c_cutoffs(p, m)[1] - 0.80
    kink = brentq(f, 0, 3) if f(0) * f(3) < 0 else float('nan')
    ms = np.array([float(r['m']) for r in ours[('B', 'strong')]])
    sB = get('B', 'strong')
    before = sB[ms <= kink] if kink == kink else sB
    w(f'strong-bundle kink: paper text "m = 2.68"; ours (c upper(m) = 0.80) m = {kink:.4f}')
    w(f'strong-bundle labour income before the kink: paper "declines by less than 4%"; ours lowest {before.min():.3f} (decline {100 - before.min():.3f} percent)')
    if tag == 'caption':
        dk = drawn[('B', 'strong')]
        dm = np.array([float(r['m']) for r in dk]); dv = np.array([float(r['index']) for r in dk])
        sec = np.abs(np.diff(dv, 2))
        j = int(np.argmax(sec)) + 1
        w(f'strong-bundle kink in the drawing (largest change of slope, panel B): between m = {dm[j - 1]:.4f} and {dm[j + 1]:.4f}, at point {dm[j]:.4f}')
    w('Drawn curves (80 points each, PDF vector drawing), largest gap in index points:')
    for panel in 'ABCD':
        for b in ('weak', 'strong'):
            dv = np.array([float(r['index']) for r in drawn[(panel, b)]])
            dm = np.array([float(r['m']) for r in drawn[(panel, b)]])
            ov = get(panel, b)
            om = np.array([float(r['m']) for r in ours[(panel, b)]])
            assert np.max(np.abs(dm - om)) < 1e-3, 'grid of m differs from the drawing'
            gap = np.abs(dv - ov)
            k = int(np.argmax(gap))
            w(f'  panel {panel} {b:6s}: end point drawn {dv[-1]:.3f} ours {ov[-1]:.3f}; largest gap {gap[k]:.4f} at m = {om[k]:.3f} '
              f'(drawn {dv[k]:.3f}, ours {ov[k]:.3f}): {"agree" if gap.max() < 0.05 else "DIFFER"}')

# Figure 1 cutoffs at the Figure 1 values
w('')
w('=== Figure 1 cutoffs (Figure 1 values; demand plays no part), drawn against ours')
p1 = M.fig1_params()
d1 = load(os.path.join(out, 'fig1_drawn.csv'), lambda r: r['curve'])
for nm, idx in (('c_lower', 0), ('c_upper', 1)):
    dm = np.array([float(r['m']) for r in d1[nm]]); dc = np.array([float(r['c']) for r in d1[nm]])
    oc = np.array([M.c_cutoffs(p1, m)[idx] for m in dm])
    gap = np.abs(dc - oc)
    w(f'  {nm}: {len(dm)} drawn points, m from {dm.min():.3f} to {dm.max():.3f}; largest gap {gap.max():.5f} in c: '
      f'{"agree" if gap.max() < 0.002 else "DIFFER"}')
w(f'  kappa: paper 0.875, ours {p1.kappa:.6f}; Omega_H: paper "about 0.55", ours {p1.OmegaH:.6f}')
open(os.path.join(out, 'checks.txt'), 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
