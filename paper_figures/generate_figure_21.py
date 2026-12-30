#!/usr/bin/env python3
"""Figure 21 -- Held-out valid prediction horizon by case.

Reads (paths relative to the repository root):
  final_thesis_package_v001/results/02_forecasting/rc/selected/rc_full64_selected_v003_seedrobust/test/metrics_physical.json
  final_thesis_package_v001/results/02_forecasting/rc/selected/rc_latent8_selected_v003_seedrobust/test/metrics_physical.json
  final_thesis_package_v001/results/02_forecasting/ngrc/selected/ngrc_full64_selected_v003_stable_ridge/test/metrics_physical.json
  final_thesis_package_v001/results/02_forecasting/ngrc/selected/ngrc_latent8_selected_v002/test/metrics_physical.json
  final_thesis_package_v001/results/02_forecasting/perc/selected/perc_full64_selected_v003_seedrobust/test/metrics_physical.json
  final_thesis_package_v001/results/02_forecasting/perc/selected/perc_latent8_selected_v002_seedrobust/test/metrics_physical.json
  final_thesis_package_v001/results/02_forecasting/pinn/selected/pinn_full64_selected_v003_physics_active/test/metrics_physical.json
  final_thesis_package_v001/results/02_forecasting/pinn/selected/pinn_latent8_selected_v002_seedrobust/test/metrics_physical.json

Writes:  paper_figures/output/figure_21_heldout_prediction_horizons.pdf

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
    driver='heldout_horizons.py',
    args=['6.125', '2.71431'],
    env={'FIG_OUT': 'figure_21_heldout_prediction_horizons.pdf'},
)
