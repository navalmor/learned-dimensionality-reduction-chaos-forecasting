"""Figures 1 and 2 at the Section 5 type scale, both in physical variables.

Figure 1 (Section 2) was already physical; only its type size and axis wording
differed from the compact set. Figure 2 (Section 3) additionally stops normalising:
`u_series.npy` and `u_reconstructed.npy` are both stored in physical units, so the
physical version simply uses them as they are.

Nothing in the read-only repository is modified. The repository's own plotting
functions are called; only the style contract, the titles and the axis labels are
overridden from outside.

Run under thesis_env1 (matplotlib 3.5.3, torch 2.2.2) -- ae_sindy.visualization
imports torch at module level even though these figures never touch a model.

Drawn from the frozen simulation and AE-SINDy outputs. No model is loaded or trained.
"""
import json, os, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("pdf")
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42
import matplotlib.pyplot as plt

# Repository root, resolved from this file's location: paper_figures/_drivers/<x>.py
REPO = Path(__file__).resolve().parents[2]
OUT  = REPO / "paper_figures" / "output"
for p in ("", "ae_sindy"):
    sys.path.insert(0, str(REPO / p) if p else str(REPO))

WHICH = int(sys.argv[1]) if len(sys.argv) > 1 else 0   # 1, 2, or 0 for both

SCRATCH = Path(os.environ.get("TMPDIR", "/tmp")) / "_sec23_scratch"
SCRATCH.mkdir(parents=True, exist_ok=True)
TYPE_SCALE = float(os.environ.get("TYPE_SCALE", "1.0"))   # native: text keeps the size it has   # same scale as the 16 compact figures
LMAX, DT = 0.043, 0.1
XLAB = r"$t$ [$1/\lambda_{\max}$]"                          # Section 5 drops the word "time"

from common import plot_style as PS

_orc = PS.rc_params
def _rc(name, **ov):
    d = dict(_orc(name, **ov))
    for k in ("font.size", "axes.labelsize", "axes.titlesize",
              "xtick.labelsize", "ytick.labelsize", "legend.fontsize"):
        if k in d and isinstance(d[k], (int, float)):
            d[k] = d[k] * TYPE_SCALE
    return d
PS.rc_params = _rc

# Canvas sized to the width each figure is INCLUDED at, so the scale factor on the
# page is 1 and the native 8.5/9.5 pt text reaches the reader at that size. The
# contract's full-width canvas would be shrunk by \includegraphics and take the
# text down with it.
TEXTWIDTH_IN = 6.125
INCLUDE_W = {"simulation_field": float(os.environ.get("W1", "0.75")),
             "ae_sindy_field_triptych": float(os.environ.get("W2", "0.60"))}
_osize = PS.figure_size_in
def _size(name, *a, **k):
    w, h = _osize(name, *a, **k)
    frac = INCLUDE_W.get(name)
    if frac is None:
        return (w, h)
    target = frac * TEXTWIDTH_IN
    return (target, h * target / w)          # aspect ratio preserved
PS.figure_size_in = _size

B = REPO / "final_thesis_package_v001/results"
u = np.load(B / "00_simulation/u_series.npy")                                   # physical, float64
rec = np.load(B / "01_ae_sindy/latent8_trial014_representation/latent_data/u_reconstructed.npy")
stats = json.loads((B / "01_ae_sindy/latent8_trial014_representation/repro_latent8_trial014"
                      / "normalization_stats.json").read_text())

# ---- panel letters at the Section 5 size: the helper defaults to 13 pt ----------
import common.plotting as CP
LABEL_FS = float(os.environ.get("LABEL_FS", "13.0"))
MARKER_LW = float(os.environ.get("MARKER_LW", "2.5"))   # contract default 2.0  # repo default: letters keep the size they have
_orig_labels = CP.add_panel_labels
def _labels(axes, **kw):
    kw.setdefault("fontsize", LABEL_FS)
    return _orig_labels(axes, **kw)
CP.add_panel_labels = _labels

# ---- capture the figure instead of letting the repo functions close it -----------
_real_subplots, _real_close = plt.subplots, plt.close
_grab = {}
def _subplots(*a, **k):
    fig, ax = _real_subplots(*a, **k)
    _grab["fig"] = fig
    return fig, ax

def _tidy_and_save(fig, dest):
    """Bare y labels and symbol-only legends, matching Section 5."""
    for ax in fig.axes:
        if ax.get_ylabel().strip() == r"space $x$":
            ax.set_ylabel(r"$x$")
        # The validity marker sits on the last sample, i.e. exactly on the right
        # spine, so at the contract's 2.0 pt it was drawn UNDER the frame and read
        # as part of it. Slightly thicker and raised above the frame, but still
        # clipped, so nothing extends past the panel border.
        for ln in ax.lines:
            xd = ln.get_xdata()
            if len(xd) == 2 and xd[0] == xd[1]:
                ln.set_linewidth(MARKER_LW)
                ln.set_zorder(6.0)
                ln.set_clip_on(True)

        lg = ax.get_legend()
        if lg is not None:
            for txt in lg.get_texts():
                t = txt.get_text()
                if "," in t:
                    txt.set_text(t.split(",", 1)[1].strip())
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(dest, dpi=300, bbox_inches="tight", pad_inches=0.05)
    _real_close(fig)
    print("wrote", dest)

if WHICH in (0, 1):
    # ---- Figure 1: canonical trajectory ---------------------------------------------
    from simulation.kse_simulation import save_spatiotemporal_plot
    plt.subplots, plt.close = _subplots, lambda *a, **k: None
    save_spatiotemporal_plot(
        u,
        np.arange(u.shape[1]) * (22.0 / u.shape[1]),
        np.arange(u.shape[0]) * DT,
        output_dir=str(SCRATCH), use_lyapunov=True, lambda_max=LMAX,
        lyapunov_time_label=XLAB, formats=(),
    )
    plt.subplots, plt.close = _subplots, _real_close
    _tidy_and_save(_grab.pop("fig"),
                   OUT / os.environ.get("FIG_OUT", "figure1_trajectory_compact.pdf"))

if WHICH in (0, 2):
    # ---- Figure 2: latent-8 reconstruction, physical variables ----------------------
    from ae_sindy.visualization import _plot_field_triptych_vertical
    TEST = 25000
    truth, pred = u[TEST:], rec[TEST:].astype(np.float64)
    plt.subplots, plt.close = _subplots, lambda *a, **k: None
    _plot_field_triptych_vertical(
        truth, pred,
        np.arange(truth.shape[0]) * DT * LMAX,
        title_prefix="a",
        true_title=r"$u(x,t)$",
        pred_title=r"$\hat{u}_{\mathrm{AE-SINDy}}(x,t)$",
        error_title=r"$u(x,t)-\hat{u}_{\mathrm{AE-SINDy}}(x,t)$",
        horizon_time=(truth.shape[0] - 1) * DT * LMAX,
        horizon_crossed=False,
        save_path=None, show=False, x_label=XLAB,
    )
    plt.subplots, plt.close = _subplots, _real_close
    _tidy_and_save(_grab.pop("fig"),
                   OUT / os.environ.get("FIG_OUT", "figure2_reconstruction_physical.pdf"))

    print(f"\nglobal stats (unused, normalisation NOT applied): mu={stats['mean']:.6g} sigma={stats['std']:.6g}")
    print("field limit %.3f   error limit %.3f  (physical)"
          % (np.abs(truth).max(), np.abs(truth - pred).max()))
