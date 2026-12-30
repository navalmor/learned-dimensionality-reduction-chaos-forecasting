#!/usr/bin/env python3
"""Figure 2 -- Latent-8 AE-SINDy reconstruction of the held-out field.

Reads (paths relative to the repository root):
  final_thesis_package_v001/results/00_simulation/u_series.npy
  final_thesis_package_v001/results/01_ae_sindy/latent8_trial014_representation/latent_data/u_reconstructed.npy
  final_thesis_package_v001/results/01_ae_sindy/latent8_trial014_representation/repro_latent8_trial014/normalization_stats.json

Writes:  paper_figures/output/figure_02_latent8_reconstruction.pdf

Requires PyTorch: ae_sindy.visualization imports torch at module level,
even though this figure never touches a model.

No model is loaded, trained or evaluated: the figure is drawn from the frozen
outputs listed above.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _run import run

run(
    driver='section23.py',
    args=['2'],
    env={'FIG_OUT': 'figure_02_latent8_reconstruction.pdf'},
)
