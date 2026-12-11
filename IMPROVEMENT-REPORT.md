# Improvement report: Weak Bundle, Strong Bundle: How AI Redraws Job Boundaries

| | |
|---|---|
| Study | Weak Bundle, Strong Bundle: How AI Redraws Job Boundaries |
| Authors | Luis Garicano, Jin Li and Yanhui Wu, 2026 |
| Version used | CEPR Discussion Paper 21453 (manuscript of 30 March 2026) |
| Census score before | 3 of 7: method described in detail, no code or data published (a model stated in full) |
| Census score after | 6 of 7: our code, run with the inputs as printed, matches; marks "our code", "inputs as printed" |
| Date | 11 December 2026 |
| Done by | Claude Opus 5.5 (score, search, plan, code and checks, in one run), under the census project's improvement protocol |
| Cost | 6.59 dollars at list prices (score, search, plan, code and checks) |

## 1. Summary
The paper models how AI changes which tasks a job bundles together. Its main output (Figure 4) is that in a
"weak-bundle" occupation, total human employment falls by 7 percent as AI capability rises across the range drawn. The
authors published no code. This repository solves the model with the parameters printed in the figure caption and
redraws the figure: employment falls by 7.2 percent (index 92.8 against the printed 93). Every one of the 640 plotted
points of Figure 4 agrees with the authors' drawing. The study moves from 3 to 6 of 7.

## 2. What the authors published
The paper only. See `original/README.md`.

## 3. What was improved
Code that solves the model (`model.py`) and computes Figure 4 (`figure4.py`); a script that reads the plotted points from
the vector drawing in the paper's PDF (`digitise.py`); the comparison (`compare.py`).

## 4. How it was checked

| Check | Ours | Paper |
|---|---|---|
| **Weak-bundle employment, end of range** | **92.80 (a fall of 7.2 percent)** | **a fall of 7 percent** |
| Weak-bundle labour income | 87.57 | a fall of 12 percent |
| Output | 212.2 | "over 100 percent" higher |
| Strong-bundle employment | 100 throughout | unchanged |
| Figure 4, all 640 drawn points | within 0.00003 index points | |
| Figure 1 cutoffs | within 0.00001 | |

Two differences inside the paper were found. The caption puts the strong-bundle kink at m = 2.68, but the paper's own
drawing bends between 2.43 and 2.51, and the model gives 2.479. A footnote gives Figure 4 parameters that differ from
the caption's; run as a diagnostic, they miss the drawn curves by up to 29 points, so the caption's values are the ones
drawn. Twenty-two deterministic tests pass (identities and results of the paper, an independent integration). The
census project ran the chain again from a separate copy: every output identical.

## 5. What it does not do
Figures 2 and 3 are images in the PDF and were not compared.

## 6. Choices the paper does not state
All in `improved/out/choices.tsv`. The main ones: the caption's parameters over the footnote's; 80 points from 0 to 3,
as drawn; how types exactly at a threshold are assigned (to bundled production, the paper's convention).

## 7. How to get the data
None is needed beyond the paper; see the README.

## 8. How to run it
See `improved/README.md`.

## 9. Files
`original/README.md`: what the authors published. `improved/code/`: the scripts. `improved/out/`: our outputs, the points
read from the paper's drawing, the checks and the choices. `improved/test/`: the tests.
