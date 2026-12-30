#!/usr/bin/env python3
"""Figure 6 -- RC-64 forecast composite.

Reads (paths relative to the repository root):
  final_thesis_package_v001/results/02_forecasting/rc/selected/rc_full64_selected_v003_seedrobust/validation/truth_physical.npy
  final_thesis_package_v001/results/02_forecasting/rc/selected/rc_full64_selected_v003_seedrobust/validation/pred_physical.npy
  final_thesis_package_v001/results/02_forecasting/rc/selected/rc_full64_selected_v003_seedrobust/validation/errors_physical.csv
  final_thesis_package_v001/results/02_forecasting/rc/selected/rc_full64_selected_v003_seedrobust/validation/metrics_physical.json
  final_thesis_package_v001/results/02_forecasting/rc/selected/rc_full64_selected_v003_seedrobust/config_resolved.json

Writes:  paper_figures/output/figure_06_rc64_validation_forecast.pdf

No model is loaded, trained or evaluated: the figure is drawn from the frozen
outputs listed above.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _run import run

run(
    driver='forecast_composite.py',
    args=['rc64', 'final_thesis_package_v001/results/02_forecasting/rc/selected/rc_full64_selected_v003_seedrobust', 'RC', 'full64'],
    env={'A_MODE': 'to_c_mid', 'FIG_OUT': 'figure_06_rc64_validation_forecast.pdf'},
)
