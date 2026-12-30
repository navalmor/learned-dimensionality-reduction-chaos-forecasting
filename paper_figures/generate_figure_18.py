#!/usr/bin/env python3
"""Figure 18 -- PINN-64 forecast composite.

Reads (paths relative to the repository root):
  final_thesis_package_v001/results/02_forecasting/pinn/selected/pinn_full64_selected_v003_physics_active/validation/truth_physical.npy
  final_thesis_package_v001/results/02_forecasting/pinn/selected/pinn_full64_selected_v003_physics_active/validation/pred_physical.npy
  final_thesis_package_v001/results/02_forecasting/pinn/selected/pinn_full64_selected_v003_physics_active/validation/errors_physical.csv
  final_thesis_package_v001/results/02_forecasting/pinn/selected/pinn_full64_selected_v003_physics_active/validation/metrics_physical.json
  final_thesis_package_v001/results/02_forecasting/pinn/selected/pinn_full64_selected_v003_physics_active/config_resolved.json

Writes:  paper_figures/output/figure_18_pinn64_validation_forecast.pdf

No model is loaded, trained or evaluated: the figure is drawn from the frozen
outputs listed above.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _run import run

run(
    driver='forecast_composite.py',
    args=['pinn64', 'final_thesis_package_v001/results/02_forecasting/pinn/selected/pinn_full64_selected_v003_physics_active', 'PINN', 'full64'],
    env={'A_MODE': 'to_c_mid', 'FIG_OUT': 'figure_18_pinn64_validation_forecast.pdf'},
)
