# Row 433: "Weak Bundle, Strong Bundle: How AI Redraws Job Boundaries" (Garicano, Li and Wu, CEPR DP 21453, 2026)

Code written from the paper that solves the authors' two-task model with the parameters printed in the figure
captions and redraws Figure 4 (and the cutoffs of Figure 1). The authors published no code. The model uses no data:
worker skills are uniform on [0.2, 1] squared by assumption, so every input is a printed parameter.

## Scripts
- `code/model.py`: the model. Lemmas 1 and 2, the sorting cutoff (15), the regime cutoffs (17) and (18), the
  participation thresholds (21) and (22), employment and output (25) and (26), the endogenous-price equilibrium (31),
  labour income (38), fixed-type earnings (39), (41) and welfare (20). Parameter sets `fig1_params()` (Figures 1 to 3)
  and `fig4_params()` (Figure 4 caption).
- `code/figure4.py out/ [--footnote]`: Figure 4 on 80 points of m from 0 to 3, indices to 100 at m = 0; writes
  `out/fig4_ours_<reading>.csv` and `.png`. The switch `--footnote` uses the reading of footnote 3 (only eta and muH
  changed from Figures 1 to 3), a diagnostic.
- `code/digitise.py inputs/paper.pdf out/`: reads the plotted curves of Figures 1 and 4 from the PDF's vector drawing
  (axes calibrated on tick marks and labels); writes `out/fig1_drawn.csv`, `out/fig4_drawn.csv`, `out/digitise.log`.
- `code/compare.py out/`: our values against the printed numbers and the drawn curves; writes `out/checks.txt`.
  Thresholds are in its header and were fixed before the first comparison run.
- `test/run_tests.py`: 22 deterministic checks (identities and theorems of the paper, an independent quadrature);
  writes `test/RESULT.txt`. No random numbers, so no check can fail by chance.

## Run
    python3 test/run_tests.py
    python3 code/digitise.py inputs/paper.pdf out
    python3 code/figure4.py out
    python3 code/figure4.py out --footnote
    python3 code/compare.py out
Python 3 with numpy, scipy, PyMuPDF (fitz, only for `digitise.py`) and matplotlib (optional, for the drawing).
Run time: under a minute.

## Inputs
- `inputs/paper.pdf`: the paper, public on the authors' pages (address and sha256 in `inputs/SOURCES.tsv`). It is the
  authors' copyright: fetch it from their page; do not put it in a public repository.
- No data.

## Not done
- Figures 2 and 3 (raster images in the PDF) are not compared; Figure 3's benchmark values are the same as Figure 1's
  with demand (epsilon 0.8, U-bar 0.60), and `model.equilibrium(fig1_params(), m, c)` gives their objects.

`out/choices.tsv` lists every choice the paper does not settle. `gate/` holds the search for the authors' materials
(replies and SHA256SUMS.txt).
