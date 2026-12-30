#!/usr/bin/env python3
"""Figure 11 -- NGRC-8 hyper-parameter search.

Reads (paths relative to the repository root):
  final_thesis_package_v001/configs/03_plots/optimizer_search_ngrc.json
  forecasting/data/optimizer_search/ngrc_latent8/dummy/optimizer_results.csv
  forecasting/data/optimizer_search/ngrc_latent8/forest/optimizer_results.csv
  forecasting/data/optimizer_search/ngrc_latent8/gbrt/optimizer_results.csv
  forecasting/data/optimizer_search/ngrc_latent8/gp/optimizer_results.csv

Writes:  paper_figures/output/figure_11_ngrc8_hyperparameter_search.pdf

No model is loaded, trained or evaluated: the figure is drawn from the frozen
outputs listed above.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _run import run

# Declared canvas height. bbox_inches="tight" crops to the ink and the
# manuscript then rescales to the text width, so the height that reaches the
# page is saved_h * textwidth / saved_w. This value was fitted so that the
# figure renders at the target height used throughout the paper; it is pinned
# rather than recomputed so the figure matches the published one exactly.

run(
    driver='search_composite.py',
    args=['ngrc8', 'none', 'forecasting/data/optimizer_search/ngrc_latent8', 'optimizer_search_ngrc.json', '6.125', '3.11690'],
    env={'H_RATIO': '1.35', 'TYPE_MODE': 'up', 'FIG_OUT': 'figure_11_ngrc8_hyperparameter_search.pdf'},
)
