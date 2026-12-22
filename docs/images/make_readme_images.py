"""Generate the image in README.rst, using the code in 01-grin-lens-basics.ipynb."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import pygrin

# not in docs/images because the pages of older releases on pypi.org link to docs/pitch.png
DOCS = Path(__file__).resolve().parents[1]


def make_pitch():
    """Paths of rays through a full-pitch lens, from a point and from a collimated beam."""
    n0 = 1.608  # centerline index of refraction
    length = 1  # mm
    diameter = 0.25  # mm
    pitch = 1
    radius = diameter / 2

    # range of launch angles in air, and then in the lens
    max_angle = pygrin.max_angle(n0, pitch, length, diameter)
    angles = np.arcsin(np.sin(np.linspace(-max_angle, max_angle, 6)) / n0)

    _, (top, bottom) = plt.subplots(2, 1, figsize=(10, 10))
    for angle in angles:
        z, r = pygrin.meridional_curve(n0, pitch, length, 0, angle)
        top.plot(z, r, lw=0.5)
    top.set_title("Full Pitch GRIN Lens, Focus-to-Focus")

    for height in np.linspace(-radius, radius, 6):
        z, r = pygrin.meridional_curve(n0, pitch, length, height, 0)
        bottom.plot(z, r, lw=0.5)
    bottom.set_title("Full Pitch GRIN Lens, Parallel-to-Parallel")

    for ax in (top, bottom):
        ax.plot([0.25 * length, 0.25 * length], [-radius, radius], ":k")
        ax.plot([0.5 * length, 0.5 * length], [-radius, radius], ":k")
        ax.set_xticks([0, 0.25, 0.5, 1.0])
        ax.set_yticks([])
        ax.set_xlabel("Pitch")

    plt.tight_layout()
    plt.savefig(DOCS / "pitch.png", dpi=300)
    plt.close()
    print(f"wrote {DOCS / 'pitch.png'}")


if __name__ == "__main__":
    plt.switch_backend("Agg")
    make_pitch()
