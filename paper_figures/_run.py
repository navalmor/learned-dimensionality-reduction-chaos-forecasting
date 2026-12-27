"""Shared launcher for the per-figure scripts in this directory.

Each ``generate_figure_NN.py`` calls :func:`run` with the exact arguments that
produced the corresponding figure in the paper. Those arguments are pinned, not
defaults, so that re-running a script reproduces the published figure rather
than a current-best version of it.

One pinned value deserves a note. The drivers take a figure width in inches,
whose default is ``442.65375 / 72.27`` -- the text width of an earlier
manuscript geometry. The published figures were built with that value, so it is
kept. The present two-column geometry is wider, which means the figures are
scaled slightly on the page rather than drawn at their printed size. Correcting
it would change every figure and make them disagree with the paper, so the
value stays and this note records why.
"""
import os
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DRIVERS = HERE / "_drivers"
OUTPUT = HERE / "output"


def run(driver: str, args=(), env=None) -> None:
    """Execute a driver in this interpreter with the given argv and environment.

    Run one figure per process. The drivers patch module-level plotting state
    (the style contract's ``rc_params``, among others), so executing two in the
    same interpreter would compound those patches and change the type sizes.
    ``generate_all.py`` therefore uses a subprocess per figure.
    """
    script = DRIVERS / driver
    if not script.exists():
        raise SystemExit(f"driver not found: {script}")

    saved_argv, saved_env = sys.argv[:], dict(os.environ)
    sys.argv = [str(script), *(str(a) for a in args)]
    if env:
        os.environ.update({k: str(v) for k, v in env.items()})
    try:
        runpy.run_path(str(script), run_name="__main__")
    finally:
        sys.argv = saved_argv
        os.environ.clear()
        os.environ.update(saved_env)
