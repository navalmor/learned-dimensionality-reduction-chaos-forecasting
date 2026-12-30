"""Held-out valid prediction horizon by case, at the Section 5 type scale.

The figure this replaces was built with matplotlib 3.8.0 and no generator survived,
so this is a fresh driver. The eight values are read from the frozen per-case
`test/metrics_physical.json` in the repository, not copied from the manuscript, so
the figure and Table 5.2 have one source.

Only the lettering changes against the old figure: every size is the old one times
TYPE_SCALE, the factor that produced the sixteen compact Section 5 figures, and the
y label drops to a bare symbol as those figures do. Points, colours, markers, the
logarithmic axis and the annotations are unchanged.

Reads the eight frozen test metrics_physical.json files. Nothing is trained.
"""
import json, os, sys
from pathlib import Path
import matplotlib
matplotlib.use("pdf")
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42
import matplotlib.pyplot as plt

# Repository root, resolved from this file's location: paper_figures/_drivers/<x>.py
REPO = Path(__file__).resolve().parents[2]
OUT  = REPO / "paper_figures" / "output"
R = REPO / "final_thesis_package_v001/results/02_forecasting"

TYPE_SCALE = float(os.environ.get("TYPE_SCALE", "0.72"))
W_IN = float(sys.argv[1]) if len(sys.argv) > 1 else 442.65375 / 72.27
H_IN = float(sys.argv[2]) if len(sys.argv) > 2 else 1.96

# old sizes x TYPE_SCALE: ticks 8.5, labels 9.5, annotations 7.0, legend 5.95
TICK, LABEL, ANNOT, LEG = (s * TYPE_SCALE for s in (8.5, 9.5, 7.0, 5.95))

CASES = [  # case, family, full-state?, run directory
    ("RC-64",   "RC",   True,  "rc/selected/rc_full64_selected_v003_seedrobust"),
    ("RC-8",    "RC",   False, "rc/selected/rc_latent8_selected_v003_seedrobust"),
    ("NGRC-64", "NGRC", True,  "ngrc/selected/ngrc_full64_selected_v003_stable_ridge"),
    ("NGRC-8",  "NGRC", False, "ngrc/selected/ngrc_latent8_selected_v002"),
    ("PERC-64", "PERC", True,  "perc/selected/perc_full64_selected_v003_seedrobust"),
    ("PERC-8",  "PERC", False, "perc/selected/perc_latent8_selected_v002_seedrobust"),
    ("PINN-64", "PINN", True,  "pinn/selected/pinn_full64_selected_v003_physics_active"),
    ("PINN-8",  "PINN", False, "pinn/selected/pinn_latent8_selected_v002_seedrobust"),
]
COLOUR = {"RC": "C0", "NGRC": "C1", "PERC": "C2", "PINN": "C3"}

vals = []
for name, fam, full, run in CASES:
    m = json.loads((R / run / "test" / "metrics_physical.json").read_text())
    vals.append(round(float(m["relative_l2_horizon_time"]), 1))
print("read from frozen metrics:", dict(zip([c[0] for c in CASES], vals)))

plt.rcParams.update({"font.size": TICK, "axes.labelsize": LABEL,
                     "xtick.labelsize": TICK, "ytick.labelsize": TICK,
                     "legend.fontsize": LEG})
fig, ax = plt.subplots(figsize=(W_IN, H_IN))
for i, ((name, fam, full, _), v) in enumerate(zip(CASES, vals)):
    ax.plot(i, v, marker="o" if full else "s", ms=5.0,
            mfc=COLOUR[fam] if full else "none", mec=COLOUR[fam], mew=1.1, ls="none")
    ax.annotate(f"{v:.1f}", (i, v), textcoords="offset points", xytext=(0, 7),
                ha="center", fontsize=ANNOT)
ax.set_yscale("log")
ax.set_xticks(range(len(CASES)))
ax.set_xticklabels([c[0] for c in CASES])
ax.set_ylabel(r"$T_h$")                       # Section 5 keeps the words in the caption
ax.set_xlim(-0.6, len(CASES) - 0.4)
# headroom for the value printed above each point; multiplicative, the axis is log
_lo, _hi = min(vals), max(vals)
ax.set_ylim(_lo / 1.55, _hi * 1.80)
ax.grid(True, axis="y", which="both", lw=0.4, alpha=0.35)
ax.set_axisbelow(True)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([], [], marker="o", ls="none", color="0.35", ms=5.0, label="full state (64D)"),
                   Line2D([], [], marker="s", ls="none", mfc="none", mec="0.35", ms=5.0, label="latent (8D)")],
          loc="lower left", ncol=2, frameon=True, framealpha=0.85,
          borderpad=0.3, handletextpad=0.4, columnspacing=0.9, borderaxespad=0.4)
OUT.mkdir(parents=True, exist_ok=True)
dest = OUT / os.environ.get("FIG_OUT", "figure_heldout_horizons.pdf")
fig.savefig(dest, dpi=300, bbox_inches="tight", pad_inches=0.04)
print("wrote", dest)
