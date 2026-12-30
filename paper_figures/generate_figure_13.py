#!/usr/bin/env python3
"""Figure 13 -- PERC-64 hyper-parameter search.

Reads (paths relative to the repository root):
  final_thesis_package_v001/configs/03_plots/optimizer_search_perc.json
  forecasting/data/optimizer_search/perc_full64/dummy/optimizer_results.csv
  forecasting/data/optimizer_search/perc_full64/forest/optimizer_results.csv
  forecasting/data/optimizer_search/perc_full64/gbrt/optimizer_results.csv
  forecasting/data/optimizer_search/perc_full64/gp/optimizer_results.csv
  final_thesis_package_v001/results/02_forecasting/provenance/seed_robust/seed_robust_candidate_distributions.csv
  final_thesis_package_v001/results/02_forecasting/provenance/seed_robust/all_models_selected_candidates.csv
  final_thesis_package_v001/results/02_forecasting/provenance/seed_robust/old_vs_seedrobust_validation_comparison.csv

Writes:  paper_figures/output/figure_13_perc64_hyperparameter_search.pdf

No model is loaded, trained or evaluated: the figure is drawn from the frozen
outputs listed above.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _run import run

run(
    driver='search_composite.py',
    args=['perc64', 'perc_full64', 'forecasting/data/optimizer_search/perc_full64', 'optimizer_search_perc.json'],
    env={'H_RATIO': '1.35', 'TYPE_MODE': 'up', 'FIG_OUT': 'figure_13_perc64_hyperparameter_search.pdf'},
)
