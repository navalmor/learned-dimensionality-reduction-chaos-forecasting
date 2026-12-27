#!/usr/bin/env python3
"""Regenerate every figure in the paper that a script produces.

Figures 3 and 4 are TikZ diagrams drawn by LaTeX from ``figures/tikz/*.tex`` in
the manuscript source; they have no script here, so the numbering skips them.

Each figure runs in its own process -- see the note in ``_run.run``.

usage:  python generate_all.py [FIGURE ...]
        python generate_all.py            # all of them
        python generate_all.py 6 8 21     # just these
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main(argv: list[str]) -> int:
    scripts = sorted(HERE.glob("generate_figure_*.py"))
    if argv:
        wanted = {int(a) for a in argv}
        scripts = [s for s in scripts if int(s.stem.split("_")[-1]) in wanted]
        missing = wanted - {int(s.stem.split("_")[-1]) for s in scripts}
        if missing:
            print(f"no script for figure(s): {sorted(missing)}"
                  f"{'  (3 and 4 are TikZ)' if missing & {3, 4} else ''}")

    failed = []
    for s in scripts:
        n = int(s.stem.split("_")[-1])
        print(f"\n=== Figure {n} :: {s.name} " + "=" * 30)
        if subprocess.run([sys.executable, str(s)]).returncode != 0:
            failed.append(n)

    print("\n" + "=" * 54)
    print(f"{len(scripts) - len(failed)} of {len(scripts)} figures written to "
          f"{(HERE / 'output').relative_to(HERE.parent)}")
    if failed:
        print(f"FAILED: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
