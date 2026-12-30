"""Search-and-selection composite, compact layout.

  a convergence | b candidates
  c matrix      | d surrogate        (NGRC: a spans the top, b matrix, c surrogate)

Full text width, ~8.3 cm tall, so a search figure and a forecast figure share one page.

The repo's own plotting functions draw into cells of a shared GridSpec: plt.subplots is
swapped, and two figure-level calls are intercepted because the corner plots position
things in WHOLE-FIGURE coordinates -- fig.subplots_adjust for the panel block and
fig.add_axes for the colorbar. Left alone both colorbars land at the page edge.

usage: make_search_composite.py CASE MODEL_ID DATADIR CFG [W_IN] [H_IN] [TYPE_SCALE]
       MODEL_ID "none" for NGRC (deterministic: no candidate-seed panel)

Drawn from saved optimizer-search records only. No model is loaded or trained.
"""
import sys, json, math
import os as _os0
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("pdf")
matplotlib.rcParams["pdf.fonttype"] = 42        # save_figure is bypassed; avoid Type 3
matplotlib.rcParams["ps.fonttype"]  = 42
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

# Repository root, resolved from this file's location: paper_figures/_drivers/<x>.py
REPO = Path(__file__).resolve().parents[2]
OUT  = REPO / "paper_figures" / "output"
SEED = REPO/"final_thesis_package_v001/results/02_forecasting/provenance/seed_robust"
for p in ("", "forecasting/src", "forecasting/scripts"):
    sys.path.insert(0, str(REPO/p) if p else str(REPO))
sys.path.insert(0, str(Path(__file__).parent))
from common import plot_style as PS
import common.plotting as CP
import notation as _N

CASE, MODEL_ID, DATADIR, CFGNAME = sys.argv[1:5]

# Per-case layout settled figure by figure; the env vars still override. Keeping them
# here rather than in the build script means a plain rebuild reproduces what was
# approved instead of falling back to the generic defaults.
_LEG_A_BY_CASE = {c: "lower right" for c in
                  ("rc64", "rc8", "ngrc64", "ngrc8",
                   "perc64", "perc8", "pinn64", "pinn8")}
_B_MARGIN_BY_CASE = {"pinn8": "0.38"}   # its candidate panel has a high outlier row
W_IN       = float(sys.argv[5]) if len(sys.argv) > 5 else 442.65375/72.27
H_IN       = float(sys.argv[6]) if len(sys.argv) > 6 else 3.516    # renders 8.3 cm
#   bbox_inches="tight" crops to the ink, and \includegraphics[width=\textwidth]
#   then rescales, so the height on the page is saved_h x textwidth/saved_w, not
#   saved_h. 3.516 in declared -> 8.16 cm saved -> 8.29 cm rendered at 6.125 in wide.
TYPE_SCALE = float(sys.argv[7]) if len(sys.argv) > 7 else 0.72
STAR_S     = float(sys.argv[8]) if len(sys.argv) > 8 else 38.0   # pt^2, see below
STAR_LW    = float(sys.argv[9]) if len(sys.argv) > 9 else 0.40   # pt
BEST_MARKER = _os0.environ.get("BEST_MARKER", "o")   # "o" red dot, "*" the repo star
DOT_S      = 20.0   # a filled circle reads heavier than a star of equal area
MARKER_FIX = _os0.environ.get("MARKER_FIX", "margin")  # margin | noclip | none
CELL_MARGIN = 0.18  # repo uses 0.08, too little to hold a marker at a range boundary
BOX_LW     = 0.5    # box edges, whiskers and caps in panel b
MEDIAN_LW  = 0.8    # kept heavier: the median is the selection criterion
FLIER_MS   = 1.8    # outlier marker
CURVE_LW   = 0.7    # panel a: repo hardcodes 1.8 pt for a 6 in canvas
CURVE_MS   = 1.2    # panel a: repo hardcodes 3.0; 80 trials merge into a band
DASH_LW    = 1.2    # the red best-value marker in c and d (repo: 1.5)
DASH_ON, DASH_OFF = 2.1, 1.2   # pt; explicit so the pattern stops scaling with lw


# The canvas lost most of its height while text stays fixed in points, so every family
# is scaled together rather than tuned per figure.
# The contract gives the sampling matrix a smaller "dense" scale (7.5/6.5 pt) than the
# other three families (9.5/8.5 pt) because it packs 25 panels onto one canvas. TYPE_MODE
# chooses whether to keep that difference or level it.
#   asis  keep the contract's own ratio          (c is ~24% smaller than a, b, d)
#   up    raise the matrix to the others' sizes
#   down  lower every family to the matrix sizes
#   mid   level every family on the mean of the two
import os
TYPE_MODE = os.environ.get("TYPE_MODE", "asis")
_DENSE  = {"axes.labelsize": 7.5, "axes.titlesize": 7.5, "xtick.labelsize": 6.5,
           "ytick.labelsize": 6.5, "legend.fontsize": 7.0, "font.size": 7.5}
_STD    = {"axes.labelsize": 9.5, "axes.titlesize": 9.5, "xtick.labelsize": 8.5,
           "ytick.labelsize": 8.5, "legend.fontsize": 8.5, "font.size": 9.5}
_MID    = {k: (_DENSE[k] + _STD[k]) / 2 for k in _DENSE}
_MATRIX_FAMILIES = {"optimizer_sampling_matrix"}

_orc = PS.rc_params
def _rc(name, **ov):
    d = dict(_orc(name, **ov))
    tgt = None
    if TYPE_MODE == "up"   and name in _MATRIX_FAMILIES: tgt = _STD
    elif TYPE_MODE == "down":                            tgt = _DENSE
    elif TYPE_MODE == "mid":                             tgt = _MID
    for k in ("font.size", "axes.labelsize", "axes.titlesize",
              "xtick.labelsize", "ytick.labelsize", "legend.fontsize"):
        if k in d and isinstance(d[k], (int, float)):
            d[k] = (tgt[k] if tgt and k in tgt else d[k]) * TYPE_SCALE
    return d
PS.rc_params = _rc

_omk = PS.marker
def _mk(name):
    d = dict(_omk(name))
    for k in ("size_standard", "size_dense"):
        if k in d and isinstance(d[k], (int, float)):
            d[k] = d[k] * TYPE_SCALE ** 2
    return d
PS.marker = _mk

from forecasting.visualization import search_plots as SP_
from forecasting.visualization.io import load_optimizer_results
import plot_seed_robustness as SR
SP_._ps = lambda: PS

cfg = json.loads((REPO/f"final_thesis_package_v001/configs/03_plots/{CFGNAME}").read_text())["search_plots"]
SP_._PARAM_LABEL_WRAP_CHARS = 0
SP_._CATEGORICAL_VALUE_DISPLAY.update({"linear_quadratic":"Lin+quad","full":"Full",
                                       "diagonal":"diag","pairwise":"pair"})
SP_._CATEGORICAL_VALUE_DISPLAY_WRAPPED.update({"linear_quadratic":"Lin+quad","full":"Full"})
SP_._PARAM_LABEL_OVERRIDES.update(_N.PARAM)

import os as _os
H_RATIO = float(_os.environ.get("H_RATIO", "1.55"))  # bottom row : top row
HAS_CAND = MODEL_ID.lower() != "none"
parent = plt.figure(figsize=(W_IN, H_IN))
gs = parent.add_gridspec(2, 2, height_ratios=[1.0, H_RATIO] if HAS_CAND else [0.80, H_RATIO],
                         wspace=0.34, hspace=0.22,
                         left=0.070, right=0.955, top=0.955, bottom=0.115)

# ------------------------------------------------------------------ routing ------
_real_subplots, _real_add_axes, _real_adjust = plt.subplots, parent.add_axes, parent.subplots_adjust
_ctx = {"bb": None, "gsp": None, "ws": 1.0, "hs": 1.0, "key": None}
_grids, _cax = {}, []

def fake_subplots(nrows=1, ncols=1, squeeze=True, **kw):
    bb = _ctx["bb"]
    g = parent.add_gridspec(nrows, ncols, left=bb.x0, right=bb.x1, bottom=bb.y0, top=bb.y1)
    _ctx["gsp"] = g
    if _ctx.get("key"):
        _grids[_ctx["key"]] = g
    ax = np.empty((nrows, ncols), dtype=object)
    for i in range(nrows):
        for j in range(ncols):
            ax[i, j] = parent.add_subplot(g[i, j])
    if squeeze:
        return parent, (ax[0, 0] if ax.size == 1 else ax.ravel())
    return parent, ax

def fake_adjust(left=None, bottom=None, right=None, top=None, wspace=None, hspace=None):
    """Repo margins are fractions of ITS canvas -> fractions of this quadrant."""
    bb, g = _ctx["bb"], _ctx["gsp"]
    if g is None:
        return
    g.update(left=bb.x0 + (left or 0.0) * bb.width,
             right=bb.x0 + (right if right is not None else 1.0) * bb.width,
             bottom=bb.y0 + (bottom or 0.0) * bb.height,
             top=bb.y0 + (top if top is not None else 1.0) * bb.height,
             wspace=None if wspace is None else wspace * _ctx["ws"],
             hspace=None if hspace is None else hspace * _ctx["hs"])

def fake_add_axes(rect, **kw):
    """The colorbar cax: band maps into the quadrant, bar keeps its printed width."""
    bb = _ctx["bb"]; x, y, w, h = rect
    a = _real_add_axes([bb.x0 + x * bb.width, bb.y0 + y * bb.height,
                        max(w * bb.width, 0.070 / W_IN), h * bb.height], **kw)
    _cax.append(a)
    return a

def route(cell, ws=1.0, hs=1.0, key=None):
    _ctx.update(bb=cell.get_position(parent), gsp=None, ws=ws, hs=hs, key=key)
    plt.subplots = fake_subplots
    parent.add_axes = fake_add_axes
    parent.subplots_adjust = fake_adjust

for mod in (SP_, SR):
    mod.save_figure = lambda *a, **k: None
_n = [0]
def mark(): _n[0] = len(parent.axes)
def new_axes(): return parent.axes[_n[0]:]

rows  = load_optimizer_results([REPO/DATADIR])
specs = SP_.build_parameter_specs(cfg["parameters"])

# ---- (a) convergence -------------------------------------------------------------
mark(); route(gs[0, 0] if HAS_CAND else gs[0, :])
SP_.plot_optimizer_convergence(rows, metric=cfg["metric"], objective=cfg["objective"],
    output_base=OUT/"_t", formats=["pdf"], dpi=300, use_lyapunov=False, lambda_max=cfg["lambda_max"])
ax_a = new_axes()[0]
# thin the curves BEFORE taking legend handles, so the swatches match the lines
for _ln in ax_a.lines:
    _ln.set_linewidth(CURVE_LW)
    if _ln.get_marker() not in ("", "None", None):
        _ln.set_markersize(CURVE_MS)
_la = ax_a.get_legend()
if _la is not None:
    _la.remove()
    _h, _lb = ax_a.get_legend_handles_labels()
    _A_LEGEND = (_h, _lb)          # rebuilt after the panel label is positioned
    ax_a.margins(y=0.26)           # headroom for a legend along the top edge
else:
    _A_LEGEND = None

# ---- (b) candidates --------------------------------------------------------------
ax_b = None
if HAS_CAND:
    mark(); route(gs[0, 1])
    import statistics as _st
    by  = SR.load_candidate_distributions(SR._read_rows(SEED, SR._DIST_CSV))
    sel = {r["model_id"]: r for r in SR._read_rows(SEED, SR._SELECTED_CSV)}
    pub = {r["model_id"]: r for r in SR._read_rows(SEED, SR._PUBLISHED_CSV)}
    cands, prow = by[MODEL_ID], pub.get(MODEL_ID)
    # the published marker belongs only to a model whose published value IS one of the
    # ten candidate medians; it matches none of them, so it is omitted throughout
    _is_cand = prow is not None and any(
        abs(float(prow["old_selected_valid_h"]) - _st.median(v)) < 1e-9 for v in cands.values())
    SR.plot_model(MODEL_ID, cands, int(sel[MODEL_ID]["selected_candidate_rank"]),
                  float(prow["old_selected_valid_h"]) if _is_cand else None,
                  OUT, formats=["pdf"], dpi=300)
    ax_b = new_axes()[0]

# ---- (c) sampling matrix ---------------------------------------------------------
mark(); route(gs[1, 0], ws=2.6, hs=1.3, key="c")
SP_.plot_sampling_matrix(rows, specs=specs, metric=cfg["metric"], objective=cfg["objective"],
    output_base=OUT/"_t", formats=["pdf"], dpi=300, use_lyapunov=False, lambda_max=cfg["lambda_max"])
ax_c = new_axes()

# ---- (d) surrogate ---------------------------------------------------------------
mark(); route(gs[1, 1], ws=2.0, hs=1.3, key="d")
sur = cfg.get("surrogate", {})
SP_.plot_surrogate_landscape(rows, specs=specs, metric=cfg["metric"], objective=cfg["objective"],
    output_base=OUT/"_t", formats=["pdf"], dpi=300,
    max_train_points=int(sur.get("max_train_points",1200)), random_seed=int(sur.get("random_seed",0)),
    x_parameter=sur.get("x_parameter"), y_parameter=sur.get("y_parameter"),
    use_lyapunov=False, lambda_max=cfg["lambda_max"])
ax_d = new_axes()
plt.subplots, parent.add_axes, parent.subplots_adjust = _real_subplots, _real_add_axes, _real_adjust

_N.fix_figure(parent)        # T_h, hat T_h, trial, j -- panels and colorbars

# ---- best-trial star ------------------------------------------------------------
# search_plots hardcodes the star as s=220 with a 1.2 pt black edge, sized for a
# 6 in canvas; it is not read from the style contract, so scaling PS.marker does not
# touch it. At 220 the star is 0.206 in across inside a 0.22 in cell -- it fills the
# cell. The drawn collection is resized instead, since the repo is read-only. The
# star is the only single-point collection in a cell, which is how it is identified.
for _axs in (ax_c, ax_d):
    for a in _axs:
        if a in _cax:
            continue
        for coll in list(a.collections):
            try:
                if len(coll.get_offsets()) != 1:
                    continue
                if BEST_MARKER == "*":
                    coll.set_sizes([STAR_S]); coll.set_linewidth(STAR_LW)
                else:
                    # redraw at the same data point as a filled circle; the marker of an
                    # existing PathCollection cannot be changed in place
                    _off = coll.get_offsets()
                    coll.remove()
                    _sc = a.scatter(_off[:, 0], _off[:, 1], marker=BEST_MARKER, s=DOT_S,
                                    facecolors="red", edgecolors="black",
                                    linewidths=STAR_LW, zorder=5)
                    if MARKER_FIX == "noclip":
                        _sc.set_clip_on(False)      # draws whole, overhangs the spine
                    elif MARKER_FIX == "margin":
                        # margins() only affects autoscaling, and the surrogate cells are
                        # imshow, which fixes the limits and switches autoscale off -- so
                        # in panel d it did nothing. Expanding the limits works for both,
                        # and keeping the signed span handles an inverted image axis.
                        _x0, _x1 = a.get_xlim(); _y0, _y1 = a.get_ylim()
                        _dx, _dy = (_x1 - _x0) * CELL_MARGIN, (_y1 - _y0) * CELL_MARGIN
                        a.set_xlim(_x0 - _dx, _x1 + _dx)
                        a.set_ylim(_y0 - _dy, _y1 + _dy)
            except Exception:
                pass

# ---- red best-value markers ------------------------------------------------------
# Drawn as axvline(..., linestyle="--", linewidth=1.5). Matplotlib scales a named dash
# pattern BY the line width, so at 1.5 pt the period is ~8 pt and only two dashes fit a
# 15.8 pt cell. An explicit pattern is absolute, so it no longer tracks the width.
for _axs in (ax_c, ax_d):
    for a in _axs:
        if a in _cax:
            continue
        for _ln in a.lines:
            if _ln.get_color() in ("red", "#ff0000") and _ln.get_linestyle() in ("--", (0, (5.55, 2.4))):
                _ln.set_linewidth(DASH_LW)
                _ln.set_dashes([DASH_ON, DASH_OFF])

# ---- square cells in the corner plots --------------------------------------------
for _axs in (ax_c, ax_d):
    for a in _axs:
        if a not in _cax:
            a.set_box_aspect(1)

# ---- panel b legend moved inside the panel ---------------------------------------
if ax_b is not None:
    _lg = ax_b.get_legend()
    if _lg is not None:
        h = _lg.legend_handles if hasattr(_lg, "legend_handles") else _lg.legendHandles
        lab = [t.get_text() for t in _lg.get_texts()]
        _lg.remove()
        _B_LEGEND = (h, lab)          # rebuilt once the panel label is positioned
        # headroom for the legend along the top edge; raised per case where high
        # outliers reach into the band the legend occupies
        ax_b.margins(y=float(_os0.environ.get("B_MARGIN")
                             or _B_MARGIN_BY_CASE.get(CASE, "0.18")))
    else:
        _B_LEGEND = None
else:
    _B_LEGEND = None

# ---- panel b line weights --------------------------------------------------------
# plot_seed_robustness draws a 1.4 pt median and default-weight box edges, sized for a
# full-page panel. At this height the ink is thicker than the box is tall, so the boxes
# read as solid bars and the fill colour that distinguishes the winner is lost. The
# median is identified as the horizontal line lying inside a box patch; the caps sit at
# the whisker ends, outside it.
if ax_b is not None:
    for _p in ax_b.patches:
        _p.set_linewidth(BOX_LW)
    _boxes = [_p.get_window_extent() for _p in ax_b.patches]
    for _ln in ax_b.lines:
        xd, yd = _ln.get_xdata(), _ln.get_ydata()
        _ln.set_linewidth(BOX_LW)
        if _ln.get_marker() not in ("", "None", None):
            _ln.set_markersize(FLIER_MS)
            continue
        if len(yd) == 2 and yd[0] == yd[1]:                 # horizontal: median or cap
            pt = ax_b.transData.transform((sum(xd)/2, yd[0]))
            if any(b.x0 <= pt[0] <= b.x1 and b.y0 <= pt[1] <= b.y1 for b in _boxes):
                _ln.set_linewidth(MEDIAN_LW)                # inside a box -> median

# ---- horizontal y labels in the corner plots -------------------------------------
# The repo rotates them 90 degrees. Upright symbols are short enough to read flat, and
# flat labels stack without colliding when a case has six parameters.
for _axs in (ax_c, ax_d):
    for a in _axs:
        if a in _cax or not a.get_ylabel():
            continue
        a.yaxis.label.set_rotation(0)
        a.yaxis.label.set_ha("right")
        a.yaxis.label.set_va("center")
        a.yaxis.labelpad = 2.0

# ---- thin ticks until nothing collides -------------------------------------------
PAD = 4.0
def _is_numeric(lbl):
    return all((not t) or t.replace("−","-").replace("-","").replace(".","").replace(" ","").isdigit()
               for t in lbl)

def _fit(axes, which):
    parent.canvas.draw()
    items = []
    for a in axes:
        tl = a.get_xticklabels() if which == "x" else a.get_yticklabels()
        txt = [t.get_text() for t in tl]
        if not any(txt) or not _is_numeric(txt):
            continue
        locs = a.get_xticks() if which == "x" else a.get_yticks()
        lo, hi = a.get_xlim() if which == "x" else a.get_ylim()
        lo, hi = min(lo, hi), max(lo, hi)
        for t, L in zip(tl, locs):
            if t.get_text() and lo <= L <= hi:
                items.append((a, float(L), t.get_text(), t.get_window_extent()))
    items.sort(key=lambda r: r[3].x0 if which == "x" else r[3].y0)
    keep, last = {}, -1e9
    for a, L, txt, bb in items:
        p0, p1 = (bb.x0, bb.x1) if which == "x" else (bb.y0, bb.y1)
        if p0 >= last + PAD:
            keep.setdefault(a, []).append((L, txt)); last = p1
    for a in {r[0] for r in items}:
        kk = keep.get(a, [])
        (a.set_xticks if which == "x" else a.set_yticks)(
            [k[0] for k in kk], labels=[k[1] for k in kk])

for _axs in (ax_c, ax_d):
    cells = [a for a in _axs if a not in _cax]
    # a name only stands upright if, lying flat, it would touch its neighbour
    parent.canvas.draw()
    _lab = sorted((a.xaxis.label for a in cells if a.xaxis.label.get_text()),
                  key=lambda t: t.get_window_extent().x0)
    _bb = [t.get_window_extent() for t in _lab]
    _fig = parent.get_window_extent()
    if any(_bb[i].x1 + 2.0 > _bb[i+1].x0 for i in range(len(_bb)-1)) or \
       any(b.x0 < _fig.x0 - 1 or b.x1 > _fig.x1 + 1 for b in _bb):
        print("   upright x labels")
        for a in cells:
            t = a.xaxis.label
            if t.get_text():
                t.set_text(" ".join(t.get_text().split("\n")))
                t.set_rotation(90); t.set_va("top"); t.set_ha("center")
                a.xaxis.labelpad = 2.0
    for a in cells:
        tl = a.get_xticklabels()
        if tl and any(t.get_text() for t in tl) and not _is_numeric([t.get_text() for t in tl]):
            for t in tl:
                t.set_rotation(90); t.set_ha("center"); t.set_va("top")
    rows_, cols_ = {}, {}
    for a in cells:
        bb = a.get_position()
        rows_.setdefault(round(bb.y0, 4), []).append(a)
        cols_.setdefault(round(bb.x0, 4), []).append(a)
    for r in rows_.values(): _fit(r, "x")
    for c_ in cols_.values(): _fit(c_, "y")

# ---- centre a full-width panel (a) over the two panels below it -------------------
# The NGRC cases have no candidates panel, so (a) spanned the whole top row while the
# row below held two. A_MID narrows it to run from the horizontal midpoint of the
# left panel to the midpoint of the right one, measured from the axes as drawn
# rather than from the gridspec cells, which the repo's own margins do not fill.
A_MID = (_os0.environ.get("A_MID", "1" if not HAS_CAND else "0") == "1")
if A_MID and not HAS_CAND:
    def _union(grid):
        parent.canvas.draw()
        boxes = [a.get_position() for a in parent.axes
                 if a not in _cax and a.get_subplotspec() is not None
                 and a.get_subplotspec().get_gridspec() is grid]
        return (min(b.x0 for b in boxes), max(b.x1 for b in boxes)) if boxes else None
    _lo, _hi = _union(_grids.get("c")), _union(_grids.get("d"))
    if _lo and _hi:
        _x0, _x1 = 0.5 * (_lo[0] + _lo[1]), 0.5 * (_hi[0] + _hi[1])
        _pa = ax_a.get_position()
        ax_a.set_position([_x0, _pa.y0, _x1 - _x0, _pa.height])

# ---- panel labels ----------------------------------------------------------------
_INSET_PT, _GAP_PT, _DROP_PT = 1.2, 6.0, 5.0
#   1.2 pt, not 0: at 0 the label box's own edge lands on the panel's top and left
#   spines and hides them. This clears the spine while still reading as aligned.
LABEL_FS = float(sys.argv[10]) if len(sys.argv) > 10 else 6.5   # matplotlib default is 13 pt
LABEL_WEIGHT = _os0.environ.get("LABEL_WEIGHT", "bold")   # add_panel_label defaults to normal
_letters = iter("abcd")
_ab = [(CP.add_panel_label(a, next(_letters), profile="field_triptych",
                           fontsize=LABEL_FS, fontweight=LABEL_WEIGHT), a)
       for a in ([ax_a] + ([ax_b] if ax_b is not None else []))]
_corner = []
for _axs in (ax_c, ax_d):
    _cb = next((a for a in _axs if a in _cax), None)
    anchor = _cb if _cb is not None else _axs[0]
    _corner.append((CP.add_panel_label(anchor, next(_letters), profile="field_triptych",
                                       x=0.0, y=1.0, va="top", fontsize=LABEL_FS,
                                       fontweight=LABEL_WEIGHT), anchor, _cb is not None))
parent.canvas.draw()
_ins = _INSET_PT * parent.dpi / 72.0
# Align the VISIBLE box, not the text. The glyph bbox carries side bearings and the
# white patch adds padding, so anchoring on the text left the box 1.84 pt from the left
# but 2.58 pt from the top. Two passes: place, measure the drawn patch, correct.
for _lab, _ax in _ab:
    for _ in range(2):
        parent.canvas.draw()
        _b = _ax.get_window_extent()
        _bp = _lab.get_bbox_patch()
        _v = _bp.get_window_extent() if _bp is not None else _lab.get_window_extent()
        _dx, _dy = (_b.x0 + _ins) - _v.x0, (_b.y1 - _ins) - _v.y1
        _cur = _ax.transAxes.transform(_lab.get_position())
        _lab.set_position(_ax.transAxes.inverted().transform((_cur[0] + _dx, _cur[1] + _dy)))
    parent.canvas.draw()
    _v = (_lab.get_bbox_patch() or _lab).get_window_extent()
    _b = _ax.get_window_extent()
    print(f"   label {_lab.get_text()!r} AFTER : box inset L "
          f"{(_v.x0-_b.x0)/parent.dpi*72:.2f} T {(_b.y1-_v.y1)/parent.dpi*72:.2f} pt")

# ---- a and b legends, beside their labels ----------------------------------------
parent.canvas.draw()
for _lg_data, _ax_t, _lab_t, _title in ((_A_LEGEND, ax_a, _ab[0][0], "search family"),
                                        (_B_LEGEND, ax_b, _ab[1][0] if len(_ab) > 1 else None, None)):
    if _lg_data is None or _ax_t is None or _lab_t is None:
        continue
    _v = (_lab_t.get_bbox_patch() or _lab_t).get_window_extent()
    _iv = _ax_t.transAxes.inverted()
    _x0 = _iv.transform((_v.x1 + 2.5 * parent.dpi / 72.0, 0.0))[0]
    _y1 = _iv.transform((0.0, _v.y1))[1]
    # LEG_A_LOC lets a case whose curves fill the top-left put the legend elsewhere;
    # "label" keeps it anchored beside the panel letter
    _loc = (_os0.environ.get("LEG_A_LOC") or _LEG_A_BY_CASE.get(CASE, "label")) \
           if _ax_t is ax_a else "label"
    if _loc == "label":
        _kw = dict(loc="upper left", bbox_to_anchor=(_x0, _y1),
                   bbox_transform=_ax_t.transAxes)
    else:
        # inset from the corner by _INSET_PT, matching the panel label, so the legend
        # frame does not land on the axes spines
        _bx = _ax_t.get_window_extent()
        _ivx = _ax_t.transAxes.inverted()
        _vert, _horz = _loc.split()
        _ax_px = (_bx.x1 - _ins) if _horz == "right" else (_bx.x0 + _ins)
        _ay_px = (_bx.y0 + _ins) if _vert == "lower" else (_bx.y1 - _ins)
        _kw = dict(loc=_loc, bbox_to_anchor=_ivx.transform((_ax_px, _ay_px)),
                   bbox_transform=_ax_t.transAxes)
    _ax_t.legend(*_lg_data, title=_title, **_kw,
                 ncol=2, frameon=True, framealpha=0.85,
                 fontsize=5.2, title_fontsize=5.4, borderpad=0.3, handlelength=1.1,
                 columnspacing=0.8, handletextpad=0.4, labelspacing=0.3, borderaxespad=0.0)

# ---- key for the best-trial markers in c and d ------------------------------------
# The dashed line and the dot denote the same thing: the highest-scoring single trial,
# shown as its value on one parameter (diagonal) and its position on a pair (lower
# triangle). Two glyphs on ONE Line2D would draw the dot at the line's midpoint, so a
# tuple handle is used instead and HandlerTuple sets them side by side.
from matplotlib.lines import Line2D
from matplotlib.legend_handler import HandlerTuple
_k_line = Line2D([], [], color="red", linestyle="--", linewidth=DASH_LW,
                 dashes=[DASH_ON, DASH_OFF])
_k_dot  = Line2D([], [], linestyle="none", marker=BEST_MARKER, markerfacecolor="red",
                 markeredgecolor="black", markeredgewidth=STAR_LW,
                 markersize=math.sqrt(DOT_S))
parent.canvas.draw()
_fw, _fh = parent.get_window_extent().width, parent.get_window_extent().height
_gap = 4.0 * parent.dpi / 72.0
_CD_GAP_PT = 2.0                      # key's gap to the colorbar (was 6.0)
_gap_cb = _CD_GAP_PT * parent.dpi / 72.0
_drop = _DROP_PT * parent.dpi / 72.0

_keys = {}
for _k, (_lab_cd, _anch, _on_cb) in zip(("c", "d"), _corner):
    if _grids.get(_k) is None or not _on_cb:
        continue
    _ab = _anch.get_window_extent()          # the colorbar axes
    _keys[_k] = parent.legend(
        [(_k_line, _k_dot)], ["highest-scoring trial"],
        handler_map={tuple: HandlerTuple(ndivide=None, pad=0.6)},
        loc="upper right",
        bbox_to_anchor=((_ab.x0 - _gap_cb) / _fw, (_ab.y1 - _drop) / _fh),
        bbox_transform=parent.transFigure, frameon=True, framealpha=0.85,
        # HandlerTuple splits the handle between the two glyphs, so the line gets about
        # half; 3.4 leaves it ~9 pt against a 3.3 pt dash period, so two dashes show
        fontsize=5.2, borderpad=0.3, handlelength=3.4, handletextpad=0.4,
        borderaxespad=0.0)

# the panel letter now sits to the LEFT of its key; two passes, measuring the drawn box
parent.canvas.draw()
for _k, (_lab_cd, _anch, _on_cb) in zip(("c", "d"), _corner):
    _lg = _keys.get(_k)
    if _lg is None:
        continue
    for _ in range(2):
        parent.canvas.draw()
        _lgb = _lg.get_window_extent()
        _v = (_lab_cd.get_bbox_patch() or _lab_cd).get_window_extent()
        _dx, _dy = (_lgb.x0 - _gap - _v.x1), (_lgb.y1 - _v.y1)
        _cur = _anch.transAxes.transform(_lab_cd.get_position())
        _lab_cd.set_position(
            _anch.transAxes.inverted().transform((_cur[0] + _dx, _cur[1] + _dy)))

OUT.mkdir(parents=True, exist_ok=True)
dest = OUT/os.environ.get("FIG_OUT", f"figure_{CASE}_search.pdf")
parent.savefig(dest, dpi=300, bbox_inches="tight", pad_inches=0.04)
print("wrote", dest)
