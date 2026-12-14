"""Cross-section of the board's layer stack, drawn to scale vertically.

Run from the repository root:  python scripts/stackup_diagram.py [output.png]
Writes docs/images/31_board_stackup.png. The stack is JLCPCB's standard four-layer
stack JLC04121H-7628, as stored in hardware/heartbeat_radar.kicad_pcb (rev 0.2). The
rev 0.1 stack, with RO4350B under the top layer, is in git history.
"""
import sys
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams["font.family"] = ["Inter", "DejaVu Sans"]

INK, MUTED = "#1F2328", "#57606A"
COPPER, COPPER_EDGE = "#C9782C", "#8A4F17"
RF_PP, RF_PP_EDGE = "#F4E2B8", "#B7791F"            # the prepreg under the top layer, where the RF fields are
FR4, FR4_EDGE = "#DCE8C8", "#7C9A52"
MASK = "#2E8B62"

# Layers from the top down: (kind, thickness in mm)
STACK = [("cu", 0.035), ("pp", 0.2104), ("cu", 0.0152), ("core", 0.6),
         ("cu", 0.0152), ("pp", 0.2104), ("cu", 0.035)]
TOTAL = sum(t for _, t in STACK)                    # 1.121 mm of copper and laminate
S = 52.0                                            # drawing units per mm, vertical
MASK_T = 0.7                                        # drawn thicker than life so it can be seen
X0, X1 = 26.0, 106.0                                # left and right edge of the section
W, H = 204.0, 92.0
TOP = 72.0                                          # y of the top copper's upper face

fig, ax = plt.subplots(figsize=(16, 16 * H / W), dpi=170)
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")


def rect(x0, x1, y0, y1, fc, ec=None, lw=0.8, z=2):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=ec or fc, lw=lw, zorder=z))


# ---- where each layer sits ---------------------------------------------------------
levels, y = [], TOP
for kind, t in STACK:
    levels.append((kind, y - t * S, y)); y -= t * S
BOTTOM = y
(_, l1b, l1t), (_, rob, rot), (_, l2b, l2t), (_, f1b, f1t), (_, l3b, l3t), (_, f2b, f2t), (_, l4b, l4t) = levels

# ---- dielectrics ---------------------------------------------------------------------
rect(X0, X1, rob, rot, RF_PP, RF_PP_EDGE)
rect(X0, X1, f1b, f1t, FR4, FR4_EDGE)
rect(X0, X1, f2b, f2t, FR4, FR4_EDGE)

# ---- copper: what is on each layer, left to right (horizontal positions are only a sketch) --
VIA = 86.0                                          # centre of the through via, a ground via
TOP_CU = [(31, 51, "patch antenna"), (57, 61, "50 ohm line"), (67, 71, "signal"), (VIA - 3, VIA + 3, None)]
for x0, x1, _ in TOP_CU:
    rect(x0, x1, l1b, l1t, COPPER, COPPER_EDGE, z=4)
rect(X0, X1, l2b, l2t, COPPER, COPPER_EDGE, z=4)                           # inner 1: unbroken ground
for x0, x1 in ((X0, 62), (64.5, VIA - 4.2), (VIA + 4.2, X1)):              # inner 2: areas, one gap, a via clearance
    rect(x0, x1, l3b, l3t, COPPER, COPPER_EDGE, z=4)
for x0, x1 in ((X0, 40), (42, 45), (47, X1)):                              # bottom: ground round one track
    rect(x0, x1, l4b, l4t, COPPER, COPPER_EDGE, z=4)
rect(VIA - 1.3, VIA + 1.3, l4b, l1t, "#FFFFFF", COPPER_EDGE, z=5)          # the via's hole
rect(VIA - 1.3, VIA - 0.75, l4b, l1t, COPPER, COPPER_EDGE, lw=0.4, z=6)    # and its plated wall
rect(VIA + 0.75, VIA + 1.3, l4b, l1t, COPPER, COPPER_EDGE, lw=0.4, z=6)

# ---- solder mask: over everything on top except the patch, and over the bottom --------------
for x0, x1 in ((X0, 29.5), (52.5, X1)):
    rect(x0, x1, l1t, l1t + MASK_T, MASK, z=7)
rect(X0, X1, l4b - MASK_T, l4b, MASK, z=7)

# ---- notes inside the section -----------------------------------------------------------
def note(x, y, s, color=MUTED, ha="center", va="center", fs=7.4, weight="normal"):
    ax.text(x, y, s, ha=ha, va=va, fontsize=fs, color=color, fontweight=weight, zorder=9)


for (x0, x1, name), dy in zip(TOP_CU[:3], (3.2, 3.2, 3.2)):
    note((x0 + x1) / 2, l1t + dy, name, INK, fs=7.6)
note(41, l1t + 6.3, "solder mask is open here", MUTED, fs=7.0)
note(56, (rob + rot) / 2, "7628 prepreg: the 24 GHz fields stay in this layer", RF_PP_EDGE, fs=7.8, weight="bold")
note(63.25, l3b - 2.4, "gap between\nsupply areas", fs=6.8, va="top")
note(43.5, l4b - 3.0, "track", fs=6.8, va="top")
note(VIA, l4b - 3.0, "through via,\nto ground", fs=6.8, va="top")
note(47, (f1b + f1t) / 2, "FR-4 core", FR4_EDGE, fs=8.2, weight="bold")
note(38, (f2b + f2t) / 2, "7628 prepreg", FR4_EDGE, fs=8.2, weight="bold")

# ---- thickness of the whole board, on the left ------------------------------------------
xb = X0 - 6
ax.plot([xb, xb], [l4b, l1t], color=INK, lw=1.0, zorder=3)
for yy in (l4b, l1t):
    ax.plot([xb - 1.2, xb + 1.2], [yy, yy], color=INK, lw=1.0, zorder=3)
ax.text(xb - 2.2, (l4b + l1t) / 2, f"{TOTAL:.2f} mm\nabout 1.14 mm\nwith solder mask", ha="right", va="center",
        fontsize=8.2, color=INK, linespacing=1.4)

# ---- labels on the right, one per layer --------------------------------------------------
LABELS = [
    (l1t + MASK_T / 2, "Solder mask", "Opened over the two patches. Covers the vias."),
    ((l1b + l1t) / 2, "L1  Top copper, 35 µm", "All parts, the patch antennas, the 50 ohm lines, most signals."),
    ((rob + rot) / 2, "FR-4, 7628 prepreg, 0.2104 mm", "Er 4.4 by JLCPCB's figure; 4.3 assumed at 24 GHz. Loss tangent about 0.02."),
    ((l2b + l2t) / 2, "L2  Inner 1, 15 µm", "Unbroken ground. The return path for everything on top."),
    ((f1b + f1t) / 2, "FR-4 core, 0.6 mm", "Er 4.6 by JLCPCB's figure. Structural."),
    ((l3b + l3t) / 2, "L3  Inner 2, 15 µm", "One area per supply rail: +3V3_RF, +3V3_A, +3V3_D, +5V."),
    ((f2b + f2t) / 2, "FR-4, 7628 prepreg, 0.2104 mm", "Structural."),
    ((l4b + l4t) / 2, "L4  Bottom copper, 35 µm", "Ground, and the few tracks that have to cross something."),
]
XL = X1 + 16
ys = [TOP + 4.5 - i * (TOP + 4.5 - (BOTTOM - 1.0)) / (len(LABELS) - 1) for i in range(len(LABELS))]
for (yl, title, sub), yt in zip(LABELS, ys):
    ax.plot([X1 + 0.8, X1 + 6, XL - 5, XL - 1.5], [yl, yl, yt, yt], color=MUTED, lw=0.7, zorder=3)
    ax.text(XL, yt + 1.2, title, ha="left", va="center", fontsize=8.8, fontweight="bold", color=INK)
    ax.text(XL, yt - 1.7, sub, ha="left", va="center", fontsize=7.4, color=MUTED)

ax.text(4, H - 4.0, "Layer stack, rev 0.2: JLCPCB's standard four-layer FR-4 (JLC04121H-7628)", ha="left", va="center",
        fontsize=12.5, fontweight="bold", color=INK)
ax.text(4, 3.4, "Thickness is drawn to scale, except the solder mask, which is thickened to show. Widths are a sketch. "
        "Through vias only.\nThis is JLCPCB's published stack. Its Er figures are for impedance work at low frequency; "
        "the RF design assumes Er 4.3 at 24 GHz, which is not yet measured.",
        ha="left", va="center", fontsize=7.6, color=MUTED, linespacing=1.5)

out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1] / "docs/images/31_board_stackup.png"
fig.savefig(out, facecolor="white", bbox_inches="tight", pad_inches=0.15)
print("wrote", out)
