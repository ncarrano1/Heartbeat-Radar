"""To-scale sketch of the 24 GHz RF section: BGT24LTR11N16 footprint, Infineon
matching structures (UG133248 Fig. 13), isolation stubs (Fig. 17, approximate),
50-ohm lines and the two patches at 18 mm spacing. Units: mm. Chip is drawn
rotated 180 degrees from the datasheet top view so the antennas sit above it.
"""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle

CU, PAD, GND, INK, MUTE = "#B5553C", "#3B6FB6", "#6E7781", "#1F2328", "#57606A"
fig, (ax, az) = plt.subplots(1, 2, figsize=(15, 5.9), dpi=150,
                             gridspec_kw={"width_ratios": [2.1, 1]})

def rect(a, x0, y0, x1, y1, c=CU, **k):
    a.add_patch(Rectangle((min(x0, x1), min(y0, y1)), abs(x1 - x0), abs(y1 - y0),
                          fc=c, ec="none", **k))

# pad centres, rotated 180 deg: TX right, RX left, IF pins on the bottom
pins = {}
for i, n in enumerate([13, 14, 15, 16, 1]):          # top row after rotation
    pins[n] = (1.0 - 0.5 * i, 1.05)
for i, n in enumerate([5, 6, 7, 8, 9]):              # bottom row after rotation
    pins[n] = (-1.0 + 0.5 * i, -1.05)
pins.update({2: (-1.05, 0.5), 3: (-1.05, 0.0), 4: (-1.05, -0.5),
             10: (1.05, -0.5), 11: (1.05, 0.0), 12: (1.05, 0.5)})
names = {1: "VCC", 2: "VEE", 3: "RX", 4: "VEE", 5: "TX_ON", 6: "IFQ", 7: "IFI",
         8: "DIV", 9: "VCC_DIV", 10: "VEE", 11: "TX", 12: "VEE", 13: "R_TUNE",
         14: "V_TUNE", 15: "V_PTAT", 16: "VCC_PTAT"}

def draw_rf(a, detail):
    a.add_patch(Rectangle((-1.2, -1.2), 2.4, 2.4, fc="#EEF1F4", ec=MUTE, lw=1))
    rect(a, -0.75, -0.75, 0.75, 0.75, GND)
    for n, (x, y) in pins.items():
        c = CU if n in (3, 11) else (GND if names[n] == "VEE" else PAD)
        rect(a, x - .125, y - .125, x + .125, y + .125, c)
    for s, secs in ((+1, [(0.60, 1.30), (1.10, 1.29)]), (-1, [(0.60, 1.10), (1.10, 1.30)])):
        x = 1.175
        a.add_patch(Polygon([(s * x, .15), (s * (x + .95), .30), (s * (x + .95), -.30),
                             (s * x, -.15)], fc=CU, ec="none"))
        x += .95
        for w, L in secs:
            rect(a, s * x, -w / 2, s * (x + L), w / 2)
            x += L
        rect(a, s * x, -.26, s * 9.26, .26)            # 50-ohm line out to the patch axis
        rect(a, s * 9 - .26, 0, s * 9 + .26, 5.09)     # up into the inset
        px = s * 9
        a.add_patch(Polygon([(px - 2.035, 4), (px - .46, 4), (px - .46, 5.09), (px + .46, 5.09),
                             (px + .46, 4), (px + 2.035, 4), (px + 2.035, 7.17),
                             (px - 2.035, 7.17)], fc=CU, ec="none"))
        rect(a, px - .26, 4, px + .26, 5.09)
    for y0 in (() if detail else (0.5, -0.5)):          # isolation stubs at TX ground pins
        sg = 1 if y0 > 0 else -1
        ang = math.radians(32) * sg
        x0, L, w = 1.175, 2.0, .34
        dx, dy = math.cos(ang), math.sin(ang)
        nx, ny = -dy * w / 2, dx * w / 2
        a.add_patch(Polygon([(x0 + nx, y0 + ny), (x0 + L * dx + nx, y0 + L * dy + ny),
                             (x0 + L * dx - nx, y0 + L * dy - ny), (x0 - nx, y0 - ny)],
                            fc=GND, ec="none"))
        a.add_patch(Circle((x0 + L * dx, y0 + L * dy), .17, fc=GND, ec="none"))
        a.add_patch(Circle((x0 + (L - .0) * dx, y0 + (L - .0) * dy), .07, fc="white", ec="none"))

draw_rf(ax, False)
ax.set_xlim(-12.5, 12.5); ax.set_ylim(-3.2, 8.6); ax.set_aspect("equal")
ax.set_title("RF section, to scale (mm)", loc="left", fontsize=13, color=INK)
ax.annotate("", (-9, 7.9), (9, 7.9), arrowprops=dict(arrowstyle="<->", color=INK))
ax.text(0, 8.05, "18.0 between patch centres", ha="center", fontsize=10, color=INK)
ax.text(-9, 5.9, "RX patch\n4.07 x 3.17", ha="center", va="center", fontsize=9, color="white")
ax.text(9, 5.9, "TX patch\n4.07 x 3.17", ha="center", va="center", fontsize=9, color="white")
ax.text(0, -1.9, "BGT24LTR11N16\n2.4 x 2.4", ha="center", va="top", fontsize=9, color=INK)
ax.text(-6.6, 0.55, "50 ohm line, 0.52 wide", ha="center", fontsize=9, color=INK)
ax.text(6.3, 0.55, "50 ohm line, 0.52 wide", ha="center", fontsize=9, color=INK)
ax.text(-3.2, -1.0, "RX match", ha="center", fontsize=9, color=INK)
ax.text(3.9, -1.0, "TX match", ha="center", fontsize=9, color=INK)
ax.text(3.2, 2.1, "isolation stubs\n(grounded, with via)", ha="left", fontsize=9, color=INK)
ax.set_xlabel("x (mm), chip centre at 0"); ax.set_ylabel("y (mm)")
ax.grid(alpha=.2)

draw_rf(az, True)
az.set_xlim(-5.2, 5.2); az.set_ylim(-2.6, 2.6); az.set_aspect("equal")
az.set_title("Chip and matching, enlarged (stubs omitted)", loc="left", fontsize=13, color=INK)
for n, (x, y) in pins.items():
    if abs(y) > 1:
        az.text(x, y + (.32 if y > 0 else -.32), names[n], rotation=90, ha="center",
                va="bottom" if y > 0 else "top", fontsize=7, color=INK)
    else:
        az.text(x + (-.22 if x > 0 else .22), y, names[n], ha="right" if x > 0 else "left",
                va="center", fontsize=6.5, color=INK)
lab = [(1.65, .42, "taper\nL 0.95"), (2.78, .42, "0.60 wide\nL 1.30"),
       (4.07, .68, "1.10 wide\nL 1.29"), (-1.65, .42, "taper\nL 0.95"),
       (-2.68, .42, "0.60 wide\nL 1.10"), (-3.88, .68, "1.10 wide\nL 1.30")]
for x, y, t in lab:
    az.text(x, y, t, ha="center", va="bottom", fontsize=7, color=INK)
az.set_xlabel("x (mm)"); az.grid(alpha=.2)
fig.suptitle("Heartbeat radar RF section: chip rotated 180 deg from datasheet top view. "
             "Tapers widen from 0.30 to 0.60. Stub and taper placement approximate; copy exact shapes from Infineon's layout.",
             fontsize=9, color=MUTE, y=.035)
fig.tight_layout(rect=[0, .07, 1, 1])
fig.savefig("rf_section_layout.png")
print("ok")
