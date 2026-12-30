#!/usr/bin/env python3
"""Figure 1 -- Canonical KSE trajectory in physical variables.

Reads (paths relative to the repository root):
  final_thesis_package_v001/results/00_simulation/u_series.npy

Writes:  paper_figures/output/figure_01_kse_spatiotemporal_lyapunov.pdf

No model is loaded, trained or evaluated: the figure is drawn from the frozen
outputs listed above.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _run import run

run(
    driver='section23.py',
    args=['1'],
    env={'FIG_OUT': 'figure_01_kse_spatiotemporal_lyapunov.pdf'},
)
