#!/usr/bin/env python3
"""Figure 16 -- PERC-8 forecast composite.

Reads (paths relative to the repository root):
  final_thesis_package_v001/results/02_forecasting/perc/selected/perc_latent8_selected_v002_seedrobust/validation/truth_physical.npy
  final_thesis_package_v001/results/02_forecasting/perc/selected/perc_latent8_selected_v002_seedrobust/validation/pred_physical.npy
  final_thesis_package_v001/results/02_forecasting/perc/selected/perc_latent8_selected_v002_seedrobust/validation/errors_physical.csv
  final_thesis_package_v001/results/02_forecasting/perc/selected/perc_latent8_selected_v002_seedrobust/validation/metrics_physical.json
  final_thesis_package_v001/results/02_forecasting/perc/selected/perc_latent8_selected_v002_seedrobust/config_resolved.json

Writes:  paper_figures/output/figure_16_perc8_validation_forecast.pdf

No model is loaded, trained or evaluated: the figure is drawn from the frozen
outputs listed above.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _run import run

run(
    driver='forecast_composite.py',
    args=['perc8', 'final_thesis_package_v001/results/02_forecasting/perc/selected/perc_latent8_selected_v002_seedrobust', 'PERC', 'latent8'],
    env={'A_MODE': 'to_c_mid', 'FIG_OUT': 'figure_16_perc8_validation_forecast.pdf'},
)
