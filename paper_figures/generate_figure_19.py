#!/usr/bin/env python3
"""Figure 19 -- PINN-8 hyper-parameter search.

Reads (paths relative to the repository root):
  final_thesis_package_v001/configs/03_plots/optimizer_search_pinn.json
  forecasting/data/optimizer_search/pinn_latent8/dummy/optimizer_results.csv
  forecasting/data/optimizer_search/pinn_latent8/forest/optimizer_results.csv
  forecasting/data/optimizer_search/pinn_latent8/gbrt/optimizer_results.csv
  forecasting/data/optimizer_search/pinn_latent8/gp/optimizer_results.csv
  final_thesis_package_v001/results/02_forecasting/provenance/seed_robust/seed_robust_candidate_distributions.csv
  final_thesis_package_v001/results/02_forecasting/provenance/seed_robust/all_models_selected_candidates.csv
  final_thesis_package_v001/results/02_forecasting/provenance/seed_robust/old_vs_seedrobust_validation_comparison.csv

Writes:  paper_figures/output/figure_19_pinn8_hyperparameter_search.pdf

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
    args=['pinn8', 'pinn_latent8', 'forecasting/data/optimizer_search/pinn_latent8', 'optimizer_search_pinn.json', '6.125', '3.36412'],
    env={'H_RATIO': '1.35', 'TYPE_MODE': 'up', 'FIG_OUT': 'figure_19_pinn8_hyperparameter_search.pdf'},
)
