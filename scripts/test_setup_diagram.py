"""Concept of the first test with a person, side view, to scale.

Run from the repository root:  python scripts/test_setup_diagram.py [output.png]
Writes docs/images/52_test_setup_concept.png. Lengths are in metres. The housing is the
one in scripts/kicad/housing_render.py, drawn 3 times life size here so it can be seen.
The beam's tilt is Momentum's (13 degrees towards the feed, whole TX path at 24.125 GHz);
its drawn width is a sketch.
"""
import math
import pathlib
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle

plt.rcParams["font.family"] = ["Inter", "DejaVu Sans"]
INK, MUTED, LINE = "#1F2328", "#57606A", "#8C959F"
BLUE, RED, WOOD, BODY, SEAT = "#2F6FDE", "#C93C37", "#D9C7A8", "#AEB9C6", "#6E7781"
TILT = 13.0                                          # degrees
CHEST_X, CHEST_Y = 1.5, 0.98                         # front of the chest; the radar sits at x = 0, same height

fig, ax = plt.subplots(figsize=(15, 9.2), dpi=150)
ax.set_xlim(-0.78, 2.42); ax.set_ylim(-0.19, 1.772); ax.set_aspect("equal"); ax.axis("off")
fig.subplots_adjust(0, 0, 1, 1)                       # before any line width is worked out from the axes


def limb(pts, w, c, z=5):
    """A thick round-ended line, w metres wide."""
    px = w * ax.get_window_extent().width / 3.2 / fig.dpi * 72
    ax.plot(*zip(*pts), lw=px, color=c, solid_capstyle="round", solid_joinstyle="round", zorder=z)


def note(x, y, head, body="", ha="left", c=INK):
    ax.text(x, y, head, fontsize=13, weight="bold", color=c, ha=ha, va="top", zorder=12)
    if body: ax.text(x, y - 0.052, body, fontsize=11, color=MUTED, ha=ha, va="top", linespacing=1.4, zorder=12)


fig.canvas.draw()
ax.plot([-0.75, 2.4], [0, 0], color=LINE, lw=1.5)

# ---- beam: fades away from its axis --------------------------------------------------
half = 30
for a in np.linspace(half, 4, 12):
    t = np.radians(np.linspace(-a, a, 40)); r = CHEST_X - 0.02
    ax.add_patch(Polygon([(0.03, CHEST_Y)] + [(0.03 + r * math.cos(q), CHEST_Y + r * math.sin(q)) for q in t],
                         fc=BLUE, alpha=0.018, lw=0, zorder=1))
for r in np.arange(0.2, 1.45, 0.14):
    t = np.radians(np.linspace(-half + 6, half - 6, 60))
    ax.plot(0.03 + r * np.cos(t), CHEST_Y + r * np.sin(t), color=BLUE, lw=1.1, alpha=0.36, zorder=2)

# ---- table, laptop ------------------------------------------------------------------------
ax.add_patch(Rectangle((-0.72, 0.70), 0.88, 0.03, fc=WOOD, ec="#A68F66", lw=1, zorder=3))
for x in (-0.68, 0.09):
    ax.add_patch(Rectangle((x, 0), 0.03, 0.70, fc=WOOD, ec="#A68F66", lw=1, zorder=3))
ax.add_patch(Rectangle((-0.62, 0.73), 0.32, 0.013, fc="#4B5563", lw=0, zorder=5))
ax.add_patch(Polygon([(-0.31, 0.743), (-0.22, 0.95), (-0.208, 0.945), (-0.298, 0.738)], fc="#4B5563", lw=0, zorder=5))

# ---- mini tripod and the radar, leaned back so that the beam is level -------------------------
for x in (-0.075, 0.0, 0.075):
    ax.plot([-0.005, -0.005 + x], [0.83, 0.73], color=INK, lw=3, solid_capstyle="round", zorder=5)
ax.plot([-0.005, -0.012], [0.83, 0.90], color=INK, lw=4, zorder=5)
K = 3.0
th = math.radians(TILT)
def tilt(p):                                          # leaning back: the front face turns upwards
    x, y = p[0] * K / 1000, p[1] * K / 1000
    return (x * math.cos(th) - y * math.sin(th), CHEST_Y + x * math.sin(th) + y * math.cos(th))
ax.add_patch(Polygon([tilt(p) for p in ((-9, -31), (4.5, -31), (4.5, 31), (-9, 31))], fc="#39424E", ec=INK, lw=1, zorder=7))
ax.add_patch(Polygon([tilt(p) for p in ((4.5, -31), (8.3, -31), (8.3, 31), (4.5, 31))], fc="#DDE3EA", ec=INK, lw=1, zorder=7))
u = tilt((-2, -31))
t = np.linspace(0, 1, 40)[:, None]
P = [np.array(q) for q in (u, (u[0] + 0.02, 0.74), (-0.12, 0.76), (-0.30, 0.742))]
cable = (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3]
ax.plot(cable[:, 0], cable[:, 1], color=INK, lw=2.2, zorder=6)

# ---- chair and person -----------------------------------------------------------------------------
ax.add_patch(Rectangle((1.50, 0.42), 0.45, 0.035, fc=SEAT, lw=0, zorder=3))
for x in (1.53, 1.89):
    ax.add_patch(Rectangle((x, 0), 0.025, 0.42, fc=SEAT, lw=0, zorder=3))
ax.add_patch(Polygon([(1.90, 0.45), (1.935, 0.45), (2.01, 1.02), (1.975, 1.02)], fc=SEAT, lw=0, zorder=3))
limb([(1.72, 0.54), (1.31, 0.53)], 0.135, BODY, 5)                     # thigh
limb([(1.31, 0.53), (1.29, 0.09)], 0.105, BODY, 5)                     # shin
limb([(1.28, 0.045), (1.17, 0.04)], 0.075, "#8793A1", 5)                # foot
limb([(1.74, 0.58), (1.645, 0.94), (1.64, 1.05)], 0.25, BODY, 4)      # trunk: front of the chest at 1.5 m
limb([(1.665, 1.16), (1.655, 1.27)], 0.10, BODY, 4)                    # neck
ax.add_patch(Ellipse((1.63, 1.385), 0.185, 0.245, fc=BODY, lw=0, zorder=5))
limb([(1.69, 1.06), (1.67, 0.80)], 0.075, "#9AA7B5", 6)                # upper arm
limb([(1.67, 0.80), (1.43, 0.665)], 0.06, "#9AA7B5", 6)                # forearm, hand on the knee
hx, hy = np.array([[16 * math.sin(a) ** 3, 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)]
                   for a in np.linspace(0, 2 * math.pi, 80)]).T * 0.0026
ax.fill(1.583 + hx, 1.005 + hy, color=RED, zorder=8)
ax.add_patch(FancyBboxPatch((1.385, 0.632), 0.05, 0.034, boxstyle="round,pad=0.004,rounding_size=0.01", fc=RED, lw=0, zorder=9))
# the reference's link back to the laptop
ax.plot([1.39, 1.12, -0.57, -0.57], [0.64, 0.30, 0.30, 0.722], color=RED, lw=1.6, ls=(0, (4, 3)), zorder=2.5)

# ---- distance ----------------------------------------------------------------------------------------
y = 1.40
for x in (0.03, CHEST_X):
    ax.plot([x, x], [y - 0.36 if x > 1 else y - 0.30, y + 0.02], color=LINE, lw=0.9, zorder=2)
ax.annotate("", (0.03, y), (CHEST_X, y), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.3), zorder=3)
ax.text(0.76, y, "1.5 m", fontsize=14, weight="bold", ha="center", va="center", color=INK, zorder=12,
        bbox=dict(fc="white", ec="none", pad=4))
ax.plot([0.04, CHEST_X - 0.01], [CHEST_Y, CHEST_Y], color=BLUE, lw=1.4, ls=(0, (6, 4)), zorder=3)

# ---- notes ---------------------------------------------------------------------------------------------
ax.text(-0.75, 1.755, "First test with a person: concept", fontsize=20, weight="bold", color=INK, va="top")
ax.text(-0.75, 1.665, "Side view. Room and person to scale; the radar is drawn 3 times life size.", fontsize=12, color=MUTED, va="top")
note(-0.75, 1.48, "Radar in its housing", "At chest height, USB end down,\nleaned back 13° so the beam,\nwhich tilts 13° towards the USB\nend, comes out level.")
ax.plot([-0.30, -0.06], [1.26, 1.06], color=LINE, lw=0.9, zorder=3)
note(-0.52, 0.655, "Laptop", "Records I and Q over USB,\n244 samples a second.")
note(0.30, 0.655, "24 GHz beam", "Broader than drawn: it also sees anything\nelse that moves, so keep the area clear.", c=BLUE)
note(1.86, 1.48, "One person, sitting still", "Chest moves about 0.3 mm per\nheartbeat, several millimetres\nper breath.")
note(2.02, 0.80, "Reference", "Pulse oximeter or\nchest strap, to\ncompare against.", c=RED)
ax.text(0.62, 0.268, "reference heart rate, recorded at the same time", fontsize=11, color=RED, ha="center", va="top")
ax.text(-0.75, -0.06, "Concept only: no hardware exists yet. Beam direction from the Momentum simulation without the housing; its width is a sketch.",
        fontsize=10.5, color=MUTED, va="top")

out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1] / "docs" / "images" / "52_test_setup_concept.png"
fig.savefig(out, facecolor="white")
print("wrote", out)
