"""Render each initial state to a PNG without opening a window."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

from .lab import Lab


def render(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    for page in range(1, 10):
        lab = Lab(page, seed=42)
        lab.fig.savefig(directory / f"{page:02d}.png", dpi=126)
        plt.close(lab.fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("runs/screens"))
    render(parser.parse_args().out)
