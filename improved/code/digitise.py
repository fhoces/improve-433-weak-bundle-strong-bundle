"""Read the plotted curves of Figures 1 and 4 out of the paper's PDF vector drawing.

Each axes is calibrated on its own tick marks (short black lines) and the tick labels
printed next to them; a curve is a drawing path with many points in one colour.
Usage: python3 code/digitise.py inputs/paper.pdf out/
"""
import sys, csv, re
import fitz
import numpy as np

BLUE = (0.129, 0.400, 0.675)
RED = (0.698, 0.094, 0.169)


def close(c, ref, tol=0.01):
    return c is not None and all(abs(a - b) < tol for a, b in zip(c, ref))


def num(t):
    t = t.strip().replace('−', '-')
    return float(t) if re.fullmatch(r'-?\d+(\.\d+)?', t) else None


def ticks(page):
    """Black tick marks: (orientation, position, other coordinate)."""
    out = []
    for d in page.get_drawings():
        if not close(d.get('color'), (0, 0, 0), 1e-3) or len(d['items']) != 1:
            continue
        it = d['items'][0]
        if it[0] != 'l':
            continue
        p, q = it[1], it[2]
        if abs(p.y - q.y) < 1e-6 and 1.5 < abs(p.x - q.x) < 4:   # y tick (horizontal stub)
            out.append(('y', p.y, min(p.x, q.x)))
        if abs(p.x - q.x) < 1e-6 and 1.5 < abs(p.y - q.y) < 4:   # x tick (vertical stub)
            out.append(('x', p.x, max(p.y, q.y)))
    return out


def labels(page):
    res = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                v = num(s['text'])
                if v is not None:
                    x0, y0, x1, y1 = s['bbox']
                    res.append((v, (x0 + x1) / 2, (y0 + y1) / 2, x1, y0))
    return res


def label_at(page, box):
    """The number printed inside a small box (joins glyphs that come as separate spans)."""
    t = page.get_textbox(fitz.Rect(*box)).replace('\n', '').replace(' ', '')
    return num(t)


def calib(page, rect):
    """Linear maps from page coordinates to data for the axes whose plot area is rect."""
    ys, xs = [], []
    for o, pos, oth in ticks(page):
        if o == 'y' and abs(oth - (rect.x0 - 2.1)) < 1.5 and rect.y0 - 1 <= pos <= rect.y1 + 1:
            v = label_at(page, (oth - 30, pos - 4, oth - 0.5, pos + 4))
            if v is not None:
                ys.append((pos, v))
        if o == 'x' and abs(oth - (rect.y1 + 2.1)) < 1.5 and rect.x0 - 1 <= pos <= rect.x1 + 1:
            v = label_at(page, (pos - 9, oth + 0.5, pos + 9, oth + 11))
            if v is not None:
                xs.append((pos, v))
    fy = np.polyfit([p for p, v in ys], [v for p, v in ys], 1)
    fx = np.polyfit([p for p, v in xs], [v for p, v in xs], 1)
    resid = max(np.max(np.abs(np.polyval(fy, [p for p, v in ys]) - [v for p, v in ys])),
                np.max(np.abs(np.polyval(fx, [p for p, v in xs]) - [v for p, v in xs])))
    return fx, fy, len(xs), len(ys), resid


def frames(page):
    """Plot areas: the white rectangle drawn behind each axes."""
    out = []
    for d in page.get_drawings():
        if len(d['items']) == 1 and d['items'][0][0] == 're' and d.get('fill') is not None:
            r = d['rect']
            if 100 < r.width < 340 and 100 < r.height < 260:
                out.append(r)
    return out


def curves(page, colour):
    out = []
    for d in page.get_drawings():
        if close(d.get('color'), colour) and len(d['items']) > 20:
            pts = [d['items'][0][1]] + [it[2] for it in d['items']]
            out.append((d['rect'], pts))
    return out


def which_axes(rects, r):
    for i, a in enumerate(rects):
        if a.x0 - 2 <= r.x0 and r.x1 <= a.x1 + 2 and a.y0 - 2 <= r.y0 and r.y1 <= a.y1 + 2:
            return i
    return None


def main(pdf, outdir):
    doc = fitz.open(pdf)
    log = []
    # Figure 4, PDF page 22: four axes, left to right, top to bottom = panels A, B, C, D
    p = doc[21]
    ax = sorted(frames(p), key=lambda r: (round(r.y0), r.x0))
    assert len(ax) == 4, f'expected 4 axes on page 22, found {len(ax)}'
    rows = []
    for name, col in (('weak', BLUE), ('strong', RED)):
        for rect, pts in curves(p, col):
            i = which_axes(ax, rect)
            fx, fy, nx, ny, res = calib(p, ax[i])
            log.append(f'fig4 panel {"ABCD"[i]} {name}: {len(pts)} points, {nx} x ticks, {ny} y ticks, calibration residual {res:.2e}')
            for k, pt in enumerate(pts):
                rows.append(('ABCD'[i], name, k, np.polyval(fx, pt.x), np.polyval(fy, pt.y)))
    with open(f'{outdir}/fig4_drawn.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['panel', 'bundle', 'point', 'm', 'index'])
        for r in rows:
            w.writerow([r[0], r[1], r[2], f'{r[3]:.6f}', f'{r[4]:.6f}'])
    # Figure 1, PDF page 13: one axes, two black curves (dashed = c lower, solid = c upper)
    p = doc[12]
    ax = frames(p)
    assert len(ax) == 1, f'expected 1 axes on page 13, found {len(ax)}'
    fx, fy, nx, ny, res = calib(p, ax[0])
    rows = []
    for d in p.get_drawings():
        if len(d['items']) > 20 and d.get('fill') is None:
            dashed = d.get('dashes') not in (None, '[] 0', '')
            pts = [d['items'][0][1]] + [it[2] for it in d['items']]
            nm = 'c_lower' if dashed else 'c_upper'
            log.append(f'fig1 {nm}: {len(pts)} points, colour {d.get("color")}, {nx} x ticks, {ny} y ticks, calibration residual {res:.2e}')
            for k, pt in enumerate(pts):
                rows.append((nm, k, np.polyval(fx, pt.x), np.polyval(fy, pt.y)))
    with open(f'{outdir}/fig1_drawn.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['curve', 'point', 'm', 'c'])
        for r in rows:
            w.writerow([r[0], r[1], f'{r[2]:.6f}', f'{r[3]:.6f}'])
    open(f'{outdir}/digitise.log', 'w').write('\n'.join(log) + '\n')
    print('\n'.join(log))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
