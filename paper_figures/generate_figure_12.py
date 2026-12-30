#!/usr/bin/env python3
"""Figure 12 -- NGRC-8 forecast composite.

Reads (paths relative to the repository root):
  final_thesis_package_v001/results/02_forecasting/ngrc/selected/ngrc_latent8_selected_v002/validation/truth_physical.npy
  final_thesis_package_v001/results/02_forecasting/ngrc/selected/ngrc_latent8_selected_v002/validation/pred_physical.npy
  final_thesis_package_v001/results/02_forecasting/ngrc/selected/ngrc_latent8_selected_v002/validation/errors_physical.csv
  final_thesis_package_v001/results/02_forecasting/ngrc/selected/ngrc_latent8_selected_v002/validation/metrics_physical.json
  final_thesis_package_v001/results/02_forecasting/ngrc/selected/ngrc_latent8_selected_v002/config_resolved.json

Writes:  paper_figures/output/figure_12_ngrc8_validation_forecast.pdf

No model is loaded, trained or evaluated: the figure is drawn from the frozen
outputs listed above.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _run import run

run(
    driver='forecast_composite.py',
    args=['ngrc8', 'final_thesis_package_v001/results/02_forecasting/ngrc/selected/ngrc_latent8_selected_v002', 'NGRC', 'latent8'],
    env={'A_MODE': 'to_c_mid', 'FIG_OUT': 'figure_12_ngrc8_validation_forecast.pdf'},
)
