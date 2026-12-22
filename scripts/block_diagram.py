"""Hardware block diagram of the Heartbeat Radar.

Run:  python3 block_diagram.py [output.png]
"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

plt.rcParams["font.family"] = ["Inter", "DejaVu Sans"]

INK, MUTED = "#1F2328", "#57606A"
C = {  # fill, edge
    "rf": ("#E3EEFB", "#2F6FB7"),
    "ana": ("#E2F4EC", "#2E8B62"),
    "dig": ("#EEE8FA", "#6B4FB3"),
    "pwr": ("#FCF0D9", "#B7791F"),
    "ext": ("#F1F1EF", "#6B6B6B"),
    "chip": ("#F6FAFF", "#2F6FB7"),
}
W, H = 204, 118
fig, ax = plt.subplots(figsize=(17, 17 * H / W), dpi=170)
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")


def box(x, y, w, h, title, sub=None, kind="ext", fs=8.5, lw=1.3, text=True, z=2):
    f, e = C[kind]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.0",
                                fc=f, ec=e, lw=lw, zorder=z))
    if not text:
        return
    cx, cy = x + w / 2, y + h / 2
    if sub:
        ax.text(cx, cy + 1.25, title, ha="center", va="center", fontsize=fs,
                fontweight="bold", color=INK, zorder=z + 1)
        ax.text(cx, cy - 1.45, sub, ha="center", va="center", fontsize=fs - 1.6,
                color=MUTED, zorder=z + 1)
    else:
        ax.text(cx, cy, title, ha="center", va="center", fontsize=fs,
                fontweight="bold", color=INK, zorder=z + 1)


def line(pts, lw=1.3, ls="-", color=INK, end=True, start=False, z=4):
    xs, ys = zip(*pts)
    if len(pts) > 2:
        ax.plot(xs[:-1], ys[:-1], lw=lw, ls=ls, color=color, zorder=z,
                solid_capstyle="round", solid_joinstyle="round")
    style = "<|-|>" if (end and start) else ("-|>" if end else "-")
    ax.annotate("", xy=pts[-1], xytext=pts[-2], zorder=z,
                arrowprops=dict(arrowstyle=style, lw=lw, ls=ls, color=color,
                                mutation_scale=9, shrinkA=0, shrinkB=0))
    if start and len(pts) > 2:
        ax.annotate("", xy=pts[0], xytext=pts[1], zorder=z,
                    arrowprops=dict(arrowstyle="-|>", lw=lw, color=color,
                                    mutation_scale=9, shrinkA=0, shrinkB=0))


def label(x, y, s, fs=7.2, ha="center", color=MUTED, **kw):
    ax.text(x, y, s, ha=ha, va="center", fontsize=fs, color=color, zorder=6, **kw)


def badge(x, y, letters):
    for i, ch in enumerate(letters):
        key = {"R": "rf", "A": "ana", "D": "dig"}[ch]
        cx = x - i * 3.0
        ax.add_patch(Circle((cx, y), 1.25, fc="white", ec=C[key][1], lw=1.1, zorder=7))
        ax.text(cx, y - 0.05, ch, ha="center", va="center", fontsize=6.3,
                fontweight="bold", color=INK, zorder=8)


RF = C["rf"][1]

# ---------------- title
ax.text(2, 114.5, "Heartbeat Radar: hardware block diagram", fontsize=15,
        fontweight="bold", color=INK, va="center")
ax.text(2, 110.6, "24 GHz continuous-wave vital-signs radar. Design state, 11 Dec 2026 "
        "(parts chosen, schematic not yet drawn).", fontsize=8.5, color=MUTED, va="center")

# ---------------- target and antennas
box(2, 44, 10, 36, "Chest", "1 to 2 m", "ext")
box(16, 68, 13, 8, "TX patch", "6 dBi", "rf")
box(16, 47, 13, 8, "RX patch", "6 dBi", "rf")
line([(16, 72), (12, 72)], lw=2.2, color=RF)
line([(12, 51), (16, 51)], lw=2.2, color=RF)
line([(22.5, 56), (22.5, 67)], lw=0.9, color=MUTED, start=True)
label(24, 61.5, "18 mm\n45 dB isolation", ha="left", fs=6.8)

box(33, 68, 15, 8, "Matching +", "isolation stubs", "rf")
box(33, 47, 15, 8, "Matching", "to 50 Ω", "rf")
line([(54, 72), (48, 72)], lw=2.2, color=RF)
line([(33, 72), (29, 72)], lw=2.2, color=RF)
line([(29, 51), (33, 51)], lw=2.2, color=RF)
line([(48, 51), (54, 51)], lw=2.2, color=RF)

# ---------------- transceiver
box(51, 33, 34, 59, "", kind="chip", lw=1.8, text=False, z=1)
ax.text(68, 38.6, "BGT24LTR11N16", ha="center", va="center", fontsize=10,
        fontweight="bold", color=INK)
ax.text(68, 35.4, "Infineon 24 GHz transceiver", ha="center", va="center",
        fontsize=7, color=MUTED)
badge(83, 90, "R")
box(54, 68, 9, 8, "PA", "+6 dBm", "rf")
box(67, 68, 15, 8, "VCO", "24.05–24.25 GHz", "rf")
box(54, 47, 9, 8, "LNA", None, "rf")
box(67, 42, 15, 20, "I/Q", "mixer", "rf")
box(54, 81, 11, 7, "PTAT", "tuning source", "rf", fs=8)
box(69, 81, 13, 7, "÷ 8192", "divider", "rf", fs=8)
line([(67, 72), (63, 72)], lw=2.2, color=RF)
line([(74.5, 68), (74.5, 62)], lw=2.2, color=RF)
label(76.3, 65, "LO", ha="left")
line([(63, 51), (67, 51)], lw=2.2, color=RF)
line([(61, 81), (61, 78.6), (70, 78.6), (70, 76)])
label(65.5, 79.7, "V_TUNE", fs=6.2)
line([(77.5, 76), (77.5, 81)], lw=2.2, color=RF)

# ---------------- baseband
for y, name in ((57, "IFI"), (46, "IFQ")):
    box(89, y - 3.5, 10, 7, "RC", "160 Hz", "ana", fs=8)
    box(102, y - 3.5, 13, 7, "OPA2388", "buffer, gain 1", "ana", fs=8)
    box(118, y - 3.5, 10, 7, "RC", "160 Hz", "ana", fs=8)
    line([(82, y), (89, y)])
    line([(99, y), (102, y)])
    line([(115, y), (118, y)])
    line([(128, y), (132, y)])
    label(87, y + 1.5, name, fs=6.6)
    badge(113.8, y + 3.5, "A")
box(132, 36, 16, 30, "", kind="ana", text=False)
ax.text(140, 53.5, "ADS131M02", ha="center", va="center", fontsize=8.5,
        fontweight="bold", color=INK, zorder=5)
ax.text(140, 49.6, "24-bit ADC\n2 ch, simultaneous\n250 SPS, gain 1", ha="center",
        va="top", fontsize=6.9, color=MUTED, zorder=5, linespacing=1.35)
badge(146.5, 66, "DA")
box(102, 26.5, 26, 7, "Reference divider", "heavily filtered mid-rail", "ana", fs=8)
badge(126.5, 33.5, "A")
line([(128, 30), (137, 30), (137, 36)])
label(138.2, 33, "AINxN", ha="left", fs=6.6)

# ---------------- microcontroller
box(156, 28, 24, 82, "", kind="dig", lw=1.8, text=False)
ax.text(168, 106.3, "STM32L432KC", ha="center", va="center", fontsize=10,
        fontweight="bold", color=INK, zorder=5)
ax.text(168, 103.1, "Cortex-M4F, 80 MHz", ha="center", va="center", fontsize=7,
        color=MUTED, zorder=5)
badge(178.3, 110, "D")
for y, s in ((96.5, "GPIO"), (84.5, "Timer capture"), (78, "GPIO"), (70, "DAC"),
             (57, "SPI + DRDY"), (45, "Clock out")):
    label(157.3, y, s, ha="left", color=INK, fs=7.4)
for y, s in ((61, "USB FS"), (44, "SWD"), (33, "LSE")):
    label(178.7, y, s, ha="right", color=INK, fs=7.4)

line([(148, 57), (156, 57)], start=True)
line([(156, 45), (148, 45)])
label(152, 46.4, "8 MHz", fs=6.6)

# control and frequency lines
line([(82, 84.5), (156, 84.5)])
label(120, 85.9, "DIV_OUT, about 2.95 MHz: firmware reads back the transmit frequency")
line([(156, 78), (85, 78)])
label(120, 79.4, "TX_ON: transmitter off for mixer-offset calibration")
box(124, 66.5, 14, 7, "2-stage RC", "+ 0 Ω link", "dig", fs=8)
line([(156, 70), (138, 70)], ls=(0, (4, 2.5)))
line([(124, 70), (82, 70)], ls=(0, (4, 2.5)))
label(104, 71.4, "optional external V_TUNE")
box(108, 93, 16, 7, "Load switch", None, "pwr", fs=8)
badge(122.6, 100, "R")
line([(156, 96.5), (124, 96.5)])
line([(108, 96.5), (75.5, 96.5), (75.5, 88)])
label(88, 97.9, "VCC_DIV, on only for a frequency check")

# ---------------- host side
box(186, 56.5, 14, 9, "USB-C", "data + 5 V", "ext")
box(186, 74, 14, 10, "PC", "Python DSP", "ext")
box(186, 40, 14, 8, "SWD header", "2×5, 1.27 mm", "ext", fs=8)
box(186, 29.5, 14, 7, "32.768 kHz", "crystal", "ext", fs=8)
line([(180, 61), (186, 61)], start=True)
line([(193, 65.5), (193, 74)], start=True)
line([(180, 44), (186, 44)], start=True)
line([(186, 33), (180, 33)])

# ---------------- power tree
ax.plot([2, 202], [23.3, 23.3], lw=0.8, color="#D0D7DE", zorder=1)
label(2, 20.3, "POWER", ha="left", fs=8, color=INK, fontweight="bold")
label(2, 17.3, "about 110 mA total", ha="left", fs=7)
box(22, 6, 18, 9, "USB 5 V", "from USB-C", "pwr")
box(46, 6, 22, 9, "1 ohm resistor", "+ bulk capacitor", "pwr")
regs = ((78, "R", "radar rail", "transceiver, PTAT, divider switch"),
        (120, "A", "analog rail", "ADC analog, buffers, reference"),
        (162, "D", "digital rail", "STM32, ADC digital"))
for x, b, name, feeds in regs:
    box(x, 6, 36, 9, f"LP5907-3.3   {name}", feeds, "pwr")
    badge(x + 34.4, 15, b)
line([(40, 10.5), (46, 10.5)])
line([(68, 10.5), (78, 10.5)])
ax.plot([73, 73, 180], [10.5, 19, 19], lw=1.3, color=INK, zorder=4,
        solid_joinstyle="round")
line([(138, 19), (138, 15)])
line([(180, 19), (180, 15)])
label(76, 20.4, "filtered 5 V", ha="left", fs=6.6)

# ---------------- key
kx, ky = 2, 37.5
label(kx, ky, "KEY", ha="left", fs=8, color=INK, fontweight="bold")
line([(kx, ky - 3.2), (kx + 8, ky - 3.2)], lw=2.2, color=RF)
label(kx + 9.5, ky - 3.2, "24 GHz path", ha="left")
line([(kx, ky - 6.2), (kx + 8, ky - 6.2)])
label(kx + 9.5, ky - 6.2, "baseband, digital or power", ha="left")
line([(kx, ky - 9.2), (kx + 8, ky - 9.2)], ls=(0, (4, 2.5)))
label(kx + 9.5, ky - 9.2, "optional, fitted by a 0 Ω link", ha="left")
badge(kx + 1.3, ky - 12.4, "R")
label(kx + 3.5, ky - 12.4, "supplied by that 3.3 V rail (R, A or D)", ha="left")

out = sys.argv[1] if len(sys.argv) > 1 else "system_block_diagram.png"
fig.savefig(out, bbox_inches="tight", pad_inches=0.15, facecolor="white")
print("wrote", out)
