"""Forecast composite, compact layout.

  a per-lead error | b truth / c forecast / d signed error

Full text width, rendering ~8.3 cm tall once \\includegraphics[width=\\textwidth] scales
it, so a search figure and a forecast figure share one page.

Same technique as the search composite: plt.subplots is swapped so the repo's own
plotting functions draw into cells of a shared GridSpec instead of making their own
figures.

usage: make_forecast_composite.py CASE RUNDIR MODEL REPR [W_IN] [H_IN] [TYPE_SCALE]

Drawn from saved forecast outputs only. No model is loaded or trained.
"""
import sys, os, math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("pdf")
matplotlib.rcParams["pdf.fonttype"] = 42        # save_figure is bypassed; avoid Type 3
matplotlib.rcParams["ps.fonttype"]  = 42
import matplotlib.pyplot as plt

# Repository root, resolved from this file's location: paper_figures/_drivers/<x>.py
REPO = Path(__file__).resolve().parents[2]
OUT  = REPO / "paper_figures" / "output"
for p in ("", "forecasting/src", "forecasting/scripts"):
    sys.path.insert(0, str(REPO/p) if p else str(REPO))
sys.path.insert(0, str(Path(__file__).parent))
from common import plot_style as PS
import common.plotting as CP

CASE, RUNDIR, MODEL, REPR = sys.argv[1:5]
W_IN       = float(sys.argv[5]) if len(sys.argv) > 5 else 442.65375/72.27
H_IN       = float(sys.argv[6]) if len(sys.argv) > 6 else 3.30
TYPE_SCALE = float(sys.argv[7]) if len(sys.argv) > 7 else 0.72
SPLIT, LMAX = "validation", 0.043

LABEL_FS   = 6.5    # add_panel_label defaults to 13 pt, sized for a full-page panel
LABEL_WEIGHT = os.environ.get("LABEL_WEIGHT", "bold")
CURVE_LW   = 0.9    # error curve
MARK_LW    = 0.9    # threshold / horizon / cutoff markers
LEG_FS     = 5.2
# auto|corner|right|marker. "auto" puts the letter in the top-left corner when the
# vertical markers leave room there and past the rightmost marker otherwise; a case
# listed here overrides that, and the env var overrides everything.
# these have their markers near the left spine, where a label anchored past the dotted
# cutoff reads as a label for the lines rather than for the panel
_POS_BY_CASE = {c: "right" for c in
                ("rc64", "rc8", "ngrc8", "perc8", "perc64", "pinn8", "pinn64")}
LABEL_POS  = os.environ.get("LABEL_POS") or _POS_BY_CASE.get(CASE, "auto")
# where the legends in panels a and d go. The default is "beside", hanging off the
# label in whichever corner it occupies; "between" centres them on the gap between
# the horizon and safety-cutoff markers, which only pays off when that gap is wide.
_LEG_BY_CASE = {"rc8": "between"}
LEG_POS    = os.environ.get("LEG_POS") or _LEG_BY_CASE.get(CASE, "beside")
TITLE_PAD  = 1.5    # pt between a strip and its title (matplotlib default 6.0)

_orc = PS.rc_params
def _rc(name, **ov):
    d = dict(_orc(name, **ov))
    for k in ("font.size", "axes.labelsize", "axes.titlesize",
              "xtick.labelsize", "ytick.labelsize", "legend.fontsize"):
        if k in d and isinstance(d[k], (int, float)):
            d[k] = d[k] * TYPE_SCALE
    return d
PS.rc_params = _rc

from forecasting.visualization import forecast_plots as FP

# ---------------------------------------------------------------------------------
# The washout alignment and the safety-cutoff index are handled inside the
# repository's own plotting code (forecasting/visualization/forecast_plots.py:
# _washout_offset, _true_safety_breach, _masked_from_scored_index). This driver
# only composes the four panels; it corrects nothing.
#
# save_figure is stubbed out because the repo's plotting functions each write
# their own file, and here their axes are re-parented into one shared figure.
# ---------------------------------------------------------------------------------
FP.save_figure = lambda *a, **k: None


def _marker_xs(ax):
    """Data x of every vertical marker (horizon, safety cutoff) drawn in the panel."""
    return [float(ln.get_xdata()[0]) for ln in ax.lines
            if len(ln.get_xdata()) == 2 and ln.get_xdata()[0] == ln.get_xdata()[1]]


def _place_label(lab, ax, inset_px, gap_px=3.0):
    """Top of the panel: in the left corner when that corner is clear of the
    vertical markers, otherwise just right of the rightmost marker.

    Which one is right depends on the case. Short horizons put the markers a few
    points from the left spine, so a corner label lands on them and has to be moved
    past the dotted cutoff; long horizons (NGRC-64) put them near the right spine,
    and then it is the marker-anchored label that lands on them while the corner is
    empty. Aligns the drawn patch, not the glyph bbox, and iterates because moving
    the text changes the extent it is measured from.
    """
    xs = _marker_xs(ax)
    inv = ax.transAxes.inverted()
    gap = gap_px * parent.dpi / 72.0
    mode = "right" if LABEL_POS == "right" else "corner"
    for _ in range(3):
        parent.canvas.draw()
        b = ax.get_window_extent()
        v = (lab.get_bbox_patch() or lab).get_window_extent()
        x_target = b.x1 - inset_px - v.width if mode == "right" else b.x0 + inset_px
        if xs and LABEL_POS not in ("corner", "right"):
            x_lo = ax.transData.transform((min(xs), 0.0))[0]
            fits = x_target + v.width + gap <= x_lo
            if LABEL_POS == "marker" or not fits:
                mode = "marker"
                x_hi = ax.transData.transform((max(xs), 0.0))[0]
                x_target = max(x_target, x_hi + gap)
        dx, dy = x_target - v.x0, (b.y1 - inset_px) - v.y1
        cur = ax.transAxes.transform(lab.get_position())
        lab.set_position(inv.transform((cur[0] + dx, cur[1] + dy)))
    return mode


_LEG_PROPS = dict(frameon=True, framealpha=0.85, fontsize=LEG_FS, borderpad=0.3,
                  handlelength=1.1, columnspacing=0.8, handletextpad=0.4,
                  labelspacing=0.3, borderaxespad=0.0)


def _legend_beside(ax, lab, h, lb, inset_px, gap_px=4.0, side="right", **kw):
    """Anchor a legend along the top of the panel, immediately beside its label.

    side="right" hangs it off the right edge of a top-left label; side="left" off the
    left edge of a top-right one, so label and legend stay in the same free corner.
    """
    parent.canvas.draw()
    b = ax.get_window_extent()
    v = (lab.get_bbox_patch() or lab).get_window_extent()
    inv = ax.transAxes.inverted()
    g = gap_px * parent.dpi / 72.0
    xs = _marker_xs(ax)
    if side == "between" and len(xs) > 1:
        # midpoint of the band the two markers bracket, in display coordinates
        lo, hi = (ax.transData.transform((t, 0.0))[0] for t in (min(xs), max(xs)))
        x, loc = 0.5 * (lo + hi), "upper center"
    elif side == "right":
        x, loc = v.x1 + g, "upper left"
    else:
        x, loc = v.x0 - g, "upper right"
    x = inv.transform((x, 0.0))[0]
    y1 = inv.transform((0.0, b.y1 - inset_px))[1]
    props = dict(_LEG_PROPS); props.update(kw)
    return ax.legend(h, lb, loc=loc, bbox_to_anchor=(x, y1),
                     bbox_transform=ax.transAxes, **props)

parent = plt.figure(figsize=(W_IN, H_IN))
gs = parent.add_gridspec(1, 2, width_ratios=[0.93, 1.12], wspace=0.30,
                         left=0.075, right=0.965, top=0.935, bottom=0.135)

_real = plt.subplots
def route_to(cell, hspace=None):
    def fake(nrows=1, ncols=1, squeeze=True, **kw):
        sub = cell.subgridspec(nrows, ncols, hspace=hspace) if hspace is not None \
              else cell.subgridspec(nrows, ncols)
        ax = np.empty((nrows, ncols), dtype=object)
        for i in range(nrows):
            for j in range(ncols):
                ax[i, j] = parent.add_subplot(sub[i, j])
        if squeeze:
            return parent, (ax[0, 0] if ax.size == 1 else ax.ravel())
        return parent, ax
    return fake

_n = [0]
def mark(): _n[0] = len(parent.axes)
def new_axes(): return parent.axes[_n[0]:]

# ---- (a) error curve -------------------------------------------------------------
mark(); plt.subplots = route_to(gs[0, 0])
FP.plot_relative_l2_horizon(run_dir=REPO/RUNDIR, split=SPLIT, output_base=OUT/"_t",
                            formats=["pdf"], dpi=300, use_lyapunov=True, lambda_max=LMAX)
ax_err = new_axes()[0]

# ---- (b,c,d) triptych ------------------------------------------------------------
_orig_apl = CP.add_panel_labels
_tript = []
def _apl_shifted(axes, **kw):
    out = _orig_apl(axes, **{**kw, "start": 1, "fontsize": LABEL_FS,
                             "fontweight": LABEL_WEIGHT})            # b, c, d
    _tript.extend(out); return out
CP.add_panel_labels = _apl_shifted

mark(); plt.subplots = route_to(gs[0, 1], hspace=0.46)
FP.plot_spatiotemporal_comparison(run_dir=REPO/RUNDIR, split=SPLIT, model_name=MODEL,
                                  representation=REPR, output_base=OUT/"_t",
                                  formats=["pdf"], dpi=300, use_lyapunov=True,
                                  lambda_max=LMAX)
_tri_axes = new_axes()
plt.subplots = _real
CP.add_panel_labels = _orig_apl

# Pull each title down onto its own strip. set_title resets the font to the rcParam
# default, so the size in force is read back and reapplied. The strips are drawn with
# pcolormesh, so they carry a QuadMesh rather than an image.
from matplotlib.collections import QuadMesh
# a colorbar is drawn as a QuadMesh too, so the three narrow colorbar axes match the
# same test; width separates them from the strips
_strips = [a for a in _tri_axes
           if any(isinstance(c, QuadMesh) for c in a.collections)
           and a.get_position().width > 0.1]
# the repo sets these with loc="left", x=0.35, pad=8, so they live in _left_title and
# get_title() (which reads the CENTRE title) returns empty
for _a in _strips:
    _t = _a.get_title(loc="left")
    if _t:
        _a.set_title(_t, loc="left", x=0.35, pad=TITLE_PAD,
                     fontsize=_a._left_title.get_fontsize())

# ---- optional: shorten panel a against the triptych -------------------------------
#   full    panel a spans the whole column (default)
#   to_c    its bottom edge meets the top border of strip c, so it covers strip b's band
#   to_c_mid same height, but centred vertically in the column
# Done before the label and legend are placed, since both are anchored in axes
# coordinates and a later resize would change their point offsets.
A_MODE = os.environ.get("A_MODE", "to_c_mid")   # finalised layout
if A_MODE in ("to_c", "to_c_mid") and len(_strips) == 3:
    _srt = sorted(_strips, key=lambda a: a.get_position().y0, reverse=True)   # b, c, d
    _pb, _pc, _pd = (a.get_position() for a in _srt)
    _pa = ax_err.get_position()
    if A_MODE == "to_c":          # top at c's upper border, bottom at d's lower border
        _y1, _y0 = _pc.y1, _pd.y0
    else:                         # top at b's midline, bottom at d's midline
        _y1, _y0 = (_pb.y0 + _pb.y1) / 2, (_pd.y0 + _pd.y1) / 2
    _h = _y1 - _y0
    ax_err.set_position([_pa.x0, _y0, _pa.width, _h])
    print(f"   panel a -> {A_MODE}: y {_y0:.4f} to {_y1:.4f}, height {_h:.4f}")

# ---- notation --------------------------------------------------------------------
ax_err.set_ylabel(r"$e_\ell$")
for ax in parent.axes:                       # drop the words, keep the symbols
    for get, set_ in ((ax.get_xlabel, ax.set_xlabel), (ax.get_ylabel, ax.set_ylabel)):
        t = get()
        if t.startswith("time "):    set_(t[len("time "):])
        elif t.startswith("space "): set_(t[len("space "):])

# ---- drop the default 5% x padding ------------------------------------------------
# pcolormesh fills exactly its data range and panel a's masked span stops at the last
# scored lead, so matplotlib's 5% margin shows as bare background inside the right
# spine -- 2.6 mm of white in every panel. margins() only affects autoscaling, which
# is on for a line plot and for pcolormesh (unlike imshow), so it applies here.
for _ax in [ax_err] + list(_strips):
    _ax.margins(x=0)

# ---- line weights ----------------------------------------------------------------
# the repo sizes these for a 6 in canvas; at this height the ink dominates the panel
for _ln in ax_err.lines:
    _ln.set_linewidth(CURVE_LW if _ln.get_linestyle() == "-" else MARK_LW)

# ---- legend: symbols only, the words live in the caption --------------------------
import re
def _relabel(leg):
    if leg is None:
        return None, None
    for txt in leg.get_texts():
        t = txt.get_text()
        if "Relative" in t and "error" in t:
            txt.set_text(r"$e_\ell$")
        elif "threshold" in t.lower():
            m = re.search(r"=\s*([0-9.]+)", t)
            txt.set_text(rf"$\delta = {m.group(1)}$" if m else r"$\delta$")
        elif "," in t:
            txt.set_text(t.split(",", 1)[1].strip())      # drop "Prediction horizon, "
    h = leg.legend_handles if hasattr(leg, "legend_handles") else leg.legendHandles
    return h, [t.get_text() for t in leg.get_texts()]

_h, _lb = _relabel(ax_err.get_legend())
if _h is not None:
    ax_err.get_legend().remove()
for _ax in parent.axes[1:]:                   # panel d carries one too
    _relabel(_ax.get_legend())

# ---- y limit that clears a legend along the top ------------------------------------
_peak = max((v for v in ax_err.lines[0].get_ydata() if v == v), default=1.0)
_need = _peak * 1.45
_mag = 10 ** math.floor(math.log10(_need))
ax_err.set_ylim(0.0, math.ceil(_need / (_mag/4)) * (_mag/4))

# ---- panel label a, then the legend beside it -------------------------------------
_lab_a = CP.add_panel_label(ax_err, "a", profile="field_triptych",
                            fontsize=LABEL_FS, fontweight=LABEL_WEIGHT)
parent.canvas.draw()
_INSET_PT = 2.0   # the t_lambda marker sits ~8 pt from the left spine; a 5 pt
                  # inset put the label box straight through it
_ins = _INSET_PT * parent.dpi / 72.0
_inv = ax_err.transAxes.inverted()
_mode_a = _place_label(_lab_a, ax_err, _ins)
print("label a:", _mode_a)

if _h is not None:
    if _mode_a in ("corner", "right"):
        # the label is in a free corner; the legend joins it along the same edge
        _legend_beside(ax_err, _lab_a, _h, _lb, _ins, ncol=2,
                       side=LEG_POS if LEG_POS != "beside" else
                            ("right" if _mode_a == "corner" else "left"))
    else:
        # top-right corner of the panel, inset by the same 5 pt as the label in the
        # top-left corner, so the two sit symmetrically along the top edge
        parent.canvas.draw()
        _bb = ax_err.get_window_extent()
        _x1 = _inv.transform((_bb.x1 - _ins, 0.0))[0]
        _y1 = _inv.transform((0.0, _bb.y1 - _ins))[1]
        ax_err.legend(_h, _lb, loc="upper right", bbox_to_anchor=(_x1, _y1),
                      bbox_transform=ax_err.transAxes, ncol=2, **_LEG_PROPS)

# the triptych letters: same 5 pt inset from the top-left of each panel
for _lab in _tript:
    _m = _place_label(_lab, _lab.axes, _ins)
    print("label", _lab.get_text().strip(), _m)
    # panel d carries the shared marker legend; it sits where the markers are, so
    # when they run to the right spine it moves beside the label as in panel a
    _lg = _lab.axes.get_legend()
    if _lg is not None and _m in ("corner", "right"):
        _hd = _lg.legend_handles if hasattr(_lg, "legend_handles") else _lg.legendHandles
        _lbd = [t.get_text() for t in _lg.get_texts()]
        _lg.remove()
        _legend_beside(_lab.axes, _lab, _hd, _lbd, _ins, ncol=len(_lbd),
                       side=LEG_POS if LEG_POS != "beside" else
                            ("right" if _m == "corner" else "left"))

# ---- verification: where the markers actually landed in each half -----------------
# Both halves must report the same values: the prediction horizon and, where one
# exists, the safety cutoff. Before the washout correction they differed by the
# washout length. See forecast_plots._washout_offset for why.
_srt_v = sorted(_strips, key=lambda a: a.get_position().y0, reverse=True)
print("   panel a : markers %s" % [round(x, 3) for x in sorted(_marker_xs(ax_err))])
for _a, _n in zip(_srt_v, "bcd"):
    print("   panel %s : markers %s" % (_n, [round(x, 3) for x in sorted(_marker_xs(_a))]))

OUT.mkdir(parents=True, exist_ok=True)
dest = OUT/os.environ.get("FIG_OUT", f"figure_{CASE}_forecast.pdf")
parent.savefig(dest, dpi=300, bbox_inches="tight", pad_inches=0.04)
print("wrote", dest)
