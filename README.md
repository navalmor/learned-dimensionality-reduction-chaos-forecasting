# The effectiveness of learned dimensionality reduction in forecasting spatiotemporal chaos depends on model architecture

Companion code, frozen results and figure scripts for the paper of the same name.

Four forecasting models — Reservoir Computing (RC), Next-Generation Reservoir
Computing (NGRC), Physics-Enhanced Reservoir Computing (PERC) and a
Physics-Informed Neural Network (PINN) — are compared on the one-dimensional
Kuramoto–Sivashinsky equation, each on the full 64-dimensional field and in an
8-dimensional AE-SINDy latent space. The question is whether learned
dimensionality reduction helps, and the answer turns out to depend on which
model is doing the forecasting.

Everything needed to **redraw every figure in the paper** is here, and so is
everything needed to **retrain every model from scratch** if you would rather
not take the saved outputs on trust.

## Citing

See [`CITATION.cff`](CITATION.cff). Please cite the paper rather than this
repository where the two would do the same job.

## Quick start — redraw the paper's figures

No model is trained, loaded or evaluated. Each script reads frozen arrays and
metrics from `final_thesis_package_v001/` and writes a PDF to
`paper_figures/output/`.

```bash
python paper_figures/generate_all.py          # every figure
python paper_figures/generate_all.py 6 8 21   # just these
python paper_figures/generate_figure_06.py    # one figure
```

Each `generate_figure_NN.py` is named for its figure number in the paper and
begins with a docstring listing the exact files it reads. Figures 3 and 4 are
TikZ diagrams compiled by LaTeX from the manuscript source, so the numbering
skips them; the other 19 all have a script.

`paper_figures/_drivers/` holds the four underlying drivers. The per-figure
scripts exist to pin arguments: a driver takes a canvas size and layout
options, and reproducing a published figure means passing the values that
produced it rather than today's defaults. Those values are written into the
scripts, with the reasoning, so nothing has to be remembered.

## Repository map

| path | contents |
|---|---|
| `paper_figures/` | one script per figure in the paper, plus the drivers they call |
| `final_thesis_package_v001/` | the frozen results package: configs, results, tables, manifests, result cards |
| `repro_validation/` | the validation contract: expected values, tolerances, checksums |
| `forecasting/` | RC, NGRC, PERC and PINN: models, runners, optimiser searches, plotting |
| `ae_sindy/` | the autoencoder and SINDy implementation and its runners |
| `simulation/` | the Kuramoto–Sivashinsky solver |
| `common/` | the shared plotting style contract and helpers |
| `scripts/` | the reproduction wrapper and supporting scripts |
| `tests/` | style contract, plotting conventions, dataset and release-scope tests |
| `docs/` | topic guides, listed below |

Topic guides: [environment](docs/environment.md) ·
[simulation](docs/simulation.md) · [AE-SINDy](docs/ae_sindy.md) ·
[forecasting](docs/forecasting.md) ·
[optimiser search](docs/optimizer_search.md) ·
[validation](docs/validation.md) ·
[horizon quantities](docs/horizon_quantities.md) ·
[GPU retraining](docs/advanced_latent8_gpu_retrain.md) ·
[results summary](docs/results_summary.md)

## Where each figure's data comes from

The figures read from six roots. The one most easily missed is
`forecasting/data/optimizer_search/`, which sits outside the results package
and feeds every hyper-parameter-search figure.

| figures | reads |
|---|---|
| 1 | `final_thesis_package_v001/results/00_simulation/` |
| 2 | the above plus `final_thesis_package_v001/results/01_ae_sindy/` |
| 3, 4 | nothing — TikZ, drawn by LaTeX |
| 5, 7, 9, 11, 13, 15, 17, 19 | `forecasting/data/optimizer_search/`, `final_thesis_package_v001/configs/03_plots/`, and for the stochastic models `…/results/02_forecasting/provenance/seed_robust/` |
| 6, 8, 10, 12, 14, 16, 18, 20 | `final_thesis_package_v001/results/02_forecasting/<model>/selected/<run>/validation/` |
| 21 | the same eight runs, `test/metrics_physical.json` |

Two splits are used and both are needed: the forecast composites show the
**validation** rollout, while Figure 21 reports **test** horizons.

## A correction carried by this repository

The plotting code here differs in one substantive way from the version used
for the thesis, and the difference matters.

`pred_physical.npy` and `truth_physical.npy` begin at the first *predicted*
step. `errors_physical.csv` begins at the first *scored* step, one washout
later. The thesis plotting code mixed the two: it measured the prediction
horizon on the scored axis and the safety-cutoff index on the array axis, then
drew both on one figure. Each marker was therefore correct in one half of the
figure and displaced by the washout length in the other, in opposite
directions.

Separately, runs whose metrics record only `first_unsafe_index` store a
*combined* accuracy-and-safety index. Accuracy always fires first, so that
field equals the prediction-horizon index and is not a safety cutoff at all;
drawing it placed the dotted cutoff line exactly on top of the dashed horizon
line.

Both are fixed in
[`forecasting/src/forecasting/visualization/forecast_plots.py`](forecasting/src/forecasting/visualization/forecast_plots.py)
— see `_washout_offset`, `_true_safety_breach` and `_masked_from_scored_index`.
No prediction-horizon value changes; only where the markers are drawn. Each
forecast figure prints the marker positions for all four of its panels when it
is generated, and they must agree.

## Why the results package is still called `final_thesis_package_v001`

Because renaming it would make the recorded provenance inaccurate. The
directory name appears inside the SHA-256 manifests under
`final_thesis_package_v001/manifests/`, whose purpose is to bind each recorded
result to a path and a checksum. Renaming the directory would invalidate every
one of those records in exchange for a tidier name. The package is the same
frozen artefact the thesis used, and it keeps the name it was frozen under.

## Reproducing the results rather than the figures

The figure scripts deliberately retrain nothing. If you want to go behind
them, the model code, the training code, the configurations and the optimiser
searches are all here:

- validate the frozen package against its recorded contract — [docs/validation.md](docs/validation.md)
- rerun the reproducible results on CPU — `scripts/reproduce_final_thesis.py`
- rerun the hyper-parameter searches — [docs/optimizer_search.md](docs/optimizer_search.md)
- retrain the autoencoder on GPU — [docs/advanced_latent8_gpu_retrain.md](docs/advanced_latent8_gpu_retrain.md)

## Environment

[`requirements.txt`](requirements.txt) pins the scientific stack and
[`environment-lock.yml`](environment-lock.yml) records the exact environment
used for the GPU checkpoints. See [docs/environment.md](docs/environment.md).

For the figures specifically, matplotlib's version affects the rendered output,
so the versions that produced the published figures are recorded here:

| figures | Python | numpy | matplotlib | torch |
|---|---|---|---|---|
| 5–21 | 3.11.7 | 1.26.4 | 3.8.0 | not required |
| 1, 2 | 3.8.20 | 1.24.3 | 3.5.3 | 2.2.2 |

Only Figure 2 needs PyTorch, and only because `ae_sindy.visualization` imports
it at module level; the figure never touches a model. A different matplotlib
will still produce the right figure, but not a byte-identical one.

This repository does not use Git LFS. It is about 65 MB with a largest file of
about 15 MB, so a plain `git clone` is enough.

## Licence

MIT — see [`LICENSE`](LICENSE). Third-party licences, including the
SINDy-autoencoder code this work builds on, are in [`LICENSES/`](LICENSES).

## Authors

Naval S. Mor, Kasvi Dua and Marius E. Yamakou, Friedrich-Alexander-Universität
Erlangen-Nürnberg.

The README written for the thesis release is kept at
[docs/thesis_readme_superseded.md](docs/thesis_readme_superseded.md); it
documents routes and artefacts that are outside the scope of the paper.
