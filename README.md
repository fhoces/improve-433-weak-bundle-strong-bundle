# Improvement of "Weak Bundle, Strong Bundle: How AI Redraws Job Boundaries" (Garicano, Li and Wu)

CEPR Discussion Paper 21453, 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 and 11 December 2026. It holds code and our outputs, and no copy of the paper.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published no code | (nothing of the authors' to copy) |
| `improved/` | Python code that solves the paper's model with the parameters printed in the captions and redraws Figure 4; a script that reads the plotted points from the vector drawing in the paper's PDF; the comparison; our outputs; the list of choices; tests | the census project |

## How to get the data

The model needs no data: its parameters are printed in the paper. The comparison reads the paper's PDF, which is
public on the authors' pages (addresses and hash in `improved/inputs/SOURCES.tsv`). Save it as
`improved/inputs/paper.pdf`.

## Running

Python 3 with numpy, scipy and matplotlib (and a PDF library for the digitiser; see `improved/README.md`). From
`improved/`: `python3 test/run_tests.py`, then the commands in `improved/README.md`. The census project ran the whole
chain again from a separate copy: every output file came out byte-identical.
