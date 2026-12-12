"""Check the BGT24LTR11N16 KiCad symbol and footprint against the datasheet
(V1.33) and draw the footprint with its dimensions for a visual review.

The expected pad positions are NOT copied from the footprint file. They are
typed in below as read from the package outline (Figure 3, bottom view), then
mirrored to a top view and rotated into the orientation of the pinout drawing
(Figure 2). The script then compares them with what the .kicad_mod contains.

Run from the repository root:  python scripts/footprint_check.py
Writes docs/images/18_bgt24ltr11_footprint_check.png. Units: mm.
"""
import pathlib
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, Polygon

ROOT = pathlib.Path(__file__).resolve().parent.parent
MOD = ROOT / "hardware/lib/heartbeat_radar.pretty/Infineon_TSNP-16-9_2.4x2.4mm_P0.5mm_EP1.5x1.5mm.kicad_mod"
SYM = ROOT / "hardware/lib/heartbeat_radar.kicad_sym"
OUT = ROOT / "docs/images/18_bgt24ltr11_footprint_check.png"

# ---- Datasheet data, typed in by hand -------------------------------------
# Table 8, pin definition and function. 17 is the exposed pad.
NAMES = {1: "VCC", 2: "VEE", 3: "RX", 4: "VEE", 5: "TX_ON", 6: "IFQ", 7: "IFI",
         8: "DIV_OUT", 9: "VCC_DIV", 10: "VEE", 11: "TX", 12: "VEE",
         13: "R_TUNE", 14: "V_TUNE", 15: "V_PTAT", 16: "VCC_PTAT", 17: "VEE"}

# Figure 3, BOTTOM view, x to the right and y up, origin at the package centre.
# Rows of five: "4 x 0.5 = 2" long, "2.1" apart. Columns of three: "2 x 0.5 = 1"
# long, "1.05" from the centre.
BOTTOM_VIEW = {}
for i, n in enumerate([5, 4, 3, 2, 1]):
    BOTTOM_VIEW[n] = (-1.0 + 0.5 * i, -1.05)
for i, n in enumerate([9, 10, 11, 12, 13]):
    BOTTOM_VIEW[n] = (-1.0 + 0.5 * i, +1.05)
for i, n in enumerate([8, 7, 6]):
    BOTTOM_VIEW[n] = (-1.05, 0.5 - 0.5 * i)
for i, n in enumerate([14, 15, 16]):
    BOTTOM_VIEW[n] = (+1.05, 0.5 - 0.5 * i)

# Figure 5, land pattern and stencil. The 1.3 mm side of the centre stencil
# aperture runs along the rows of five pads, the 1.2 mm side across them.
PAD, EP, PASTE_D, EP_PASTE_ALONG, EP_PASTE_ACROSS = 0.25, 1.5, 0.25, 1.3, 1.2


def expected_kicad_xy(n):
    """Bottom view -> top view -> Figure 2 orientation -> KiCad (y down)."""
    x, y = BOTTOM_VIEW[n]
    x = -x                 # look from the top instead of the bottom
    x, y = -y, x           # rotate 90 deg anticlockwise: pin 1 to the bottom right
    return (round(x, 4) + 0.0, round(-y, 4) + 0.0)


# Figure 2 (pinout, top view), as a second, independent statement of where
# each pin sits: which edge, and the order along it.
FIG2_EDGES = {"top, left to right": [9, 8, 7, 6, 5],
              "right, top to bottom": [5, 4, 3, 2, 1],
              "bottom, left to right": [13, 14, 15, 16, 1],
              "left, top to bottom": [9, 10, 11, 12, 13]}


# ---- Minimal s-expression reader for KiCad files --------------------------
def parse(text):
    out, stack, i, n = None, [], 0, len(text)
    while i < n:
        c = text[i]
        if c == "(":
            stack.append([]); i += 1
        elif c == ")":
            done = stack.pop(); i += 1
            if stack: stack[-1].append(done)
            else: out = done
        elif c == '"':
            j = i + 1; s = ""
            while text[j] != '"':
                if text[j] == "\\": j += 1
                s += text[j]; j += 1
            stack[-1].append(s); i = j + 1
        elif c.isspace():
            i += 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in "()": j += 1
            stack[-1].append(text[i:j]); i = j
    return out


def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def walk(node, key):
    for c in node:
        if isinstance(c, list):
            if c and c[0] == key: yield c
            yield from walk(c, key)


# ---- Read the footprint ----------------------------------------------------
fp = parse(MOD.read_text())
copper, paste = {}, []
for p in find(fp, "pad"):
    num, shape = p[1], p[3]
    at = tuple(float(v) for v in find(p, "at")[0][1:3])
    size = tuple(float(v) for v in find(p, "size")[0][1:3])
    layers = find(p, "layers")[0][1:]
    if num:
        copper[int(num)] = dict(at=at, size=size, shape=shape, layers=layers)
    else:
        paste.append(dict(at=at, size=size, shape=shape, layers=layers))

problems = []
def check(ok, msg):
    if not ok: problems.append(msg)
    return ok

rows = []
check(sorted(copper) == list(range(1, 18)), f"pad numbers are {sorted(copper)}")
for n in range(1, 17):
    want, got = expected_kicad_xy(n), copper[n]["at"]
    ok = check(want == got, f"pad {n}: expected {want}, file has {got}")
    ok &= check(copper[n]["size"] == (PAD, PAD), f"pad {n}: size {copper[n]['size']}")
    ok &= check(copper[n]["shape"] == "rect", f"pad {n}: shape {copper[n]['shape']}")
    ok &= check(set(copper[n]["layers"]) == {"F.Cu", "F.Mask"}, f"pad {n}: layers")
    dots = [q for q in paste if q["at"] == got and q["shape"] == "circle"]
    ok &= check(len(dots) == 1 and dots[0]["size"] == (PASTE_D, PASTE_D),
                f"pad {n}: stencil aperture")
    rows.append((n, NAMES[n], want, got, ok))
ok = check(copper[17]["at"] == (0, 0) and copper[17]["size"] == (EP, EP), "exposed pad")
big = [q for q in paste if q["shape"] != "circle"]
ok &= check(len(big) == 1 and big[0]["at"] == (0, 0)
            and big[0]["size"] == (EP_PASTE_ACROSS, EP_PASTE_ALONG),
            "exposed pad stencil aperture (rows of five are vertical here, so 1.2 wide, 1.3 tall)")
rows.append((17, NAMES[17], (0.0, 0.0), copper[17]["at"], ok))

# Figure 2: order along each edge, with the corner pads counted on both edges.
def order(pads, axis, reverse=False):
    return sorted(pads, key=lambda n: copper[n]["at"][axis], reverse=reverse)
got_edges = {
    "top, left to right": order([n for n in range(1, 17) if copper[n]["at"][1] <= -1.0], 0),
    "right, top to bottom": order([n for n in range(1, 17) if copper[n]["at"][0] >= 1.0], 1),
    "bottom, left to right": order([n for n in range(1, 17) if copper[n]["at"][1] >= 1.0], 0),
    "left, top to bottom": order([n for n in range(1, 17) if copper[n]["at"][0] <= -1.0], 1)}
for edge, want in FIG2_EDGES.items():
    check(got_edges[edge] == want, f"Figure 2 {edge}: expected {want}, got {got_edges[edge]}")

# ---- Read the symbol -------------------------------------------------------
sym = [s for s in find(parse(SYM.read_text()), "symbol") if s[1] == "BGT24LTR11N16"][0]
sym_pins = {}
for p in walk(sym, "pin"):
    if len(p) > 2 and find(p, "number"):
        num = int(find(p, "number")[0][1])
        check(num not in sym_pins, f"symbol: pin {num} appears twice")
        sym_pins[num] = (find(p, "name")[0][1], p[1])
check(sorted(sym_pins) == list(range(1, 18)), f"symbol pin numbers are {sorted(sym_pins)}")
for n, (name, etype) in sorted(sym_pins.items()):
    check(name == NAMES[n], f"symbol pin {n}: named {name}, Table 8 says {NAMES[n]}")
fp_field = [p[2] for p in walk(sym, "property") if p[1] == "Footprint"][0]
check(fp_field.split(":")[-1] == MOD.stem, f"symbol footprint field is {fp_field}")

# ---- Report ----------------------------------------------------------------
print(f"{'pad':>3}  {'name':<9} {'datasheet x, y':>16}  {'file x, y':>16}  {'symbol type':<10}")
for n, name, want, got, ok in rows:
    print(f"{n:>3}  {name:<9} {want[0]:>7.2f}, {want[1]:>5.2f}   {got[0]:>7.2f}, {got[1]:>5.2f}   "
          f"{sym_pins.get(n, ('', '?'))[1]:<10} {'ok' if ok else 'MISMATCH'}")
print("\n".join("PROBLEM: " + p for p in problems) if problems else
      "All pad positions, sizes, stencil apertures, edge orders and symbol pin names agree.")

# ---- Drawing ---------------------------------------------------------------
CU, RF, GND, INK, MUTE, PST = "#3B6FB6", "#B5553C", "#6E7781", "#1F2328", "#57606A", "#D4A72C"
fig, ax = plt.subplots(figsize=(9.2, 9.2), dpi=170)

ax.add_patch(Polygon([(-1.2, -1.2), (1.2, -1.2), (1.2, 0.6), (0.6, 1.2), (-1.2, 1.2)],
                     fc="#F3F5F7", ec=MUTE, lw=1.0, zorder=1))
ax.add_patch(Rectangle((-1.45, -1.45), 2.9, 2.9, fc="none", ec="#C24FB0", lw=0.7, ls=(0, (4, 3)), zorder=1))
for n, d in copper.items():
    (x, y), (w, h) = d["at"], d["size"]
    c = RF if n in (3, 11) else GND if NAMES[n] == "VEE" else CU
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=c, ec="none", zorder=2))
for q in paste:
    (x, y), (w, h) = q["at"], q["size"]
    if q["shape"] == "circle":
        ax.add_patch(Circle((x, y), w / 2, fc="none", ec=PST, lw=1.0, zorder=3))
    else:
        ax.add_patch(FancyBboxPatch((x - w / 2 + 0.1, y - h / 2 + 0.1), w - 0.2, h - 0.2,
                                    boxstyle="round,pad=0.1", fc="none", ec=PST, lw=1.2, zorder=3))
ax.text(0, -0.08, "17  VEE", ha="center", va="center", color="white", fontsize=11, weight="bold", zorder=4)
ax.text(0, 0.22, "copper 1.5 x 1.5\nstencil 1.2 x 1.3", ha="center", va="center",
        color="white", fontsize=7.5, zorder=4)

for n in range(1, 17):
    x, y = copper[n]["at"]
    lab = f"{n}  {NAMES[n]}"
    if x > 1.02:    ax.text(1.58, y, lab, ha="left", va="center", fontsize=9, color=INK)
    elif x < -1.02: ax.text(-1.58, y, f"{NAMES[n]}  {n}", ha="right", va="center", fontsize=9, color=INK)
    elif y < 0:     ax.text(x, -1.58, lab, ha="center", va="bottom", rotation=90, fontsize=9, color=INK)
    else:           ax.text(x, 1.58, f"{NAMES[n]}  {n}", ha="center", va="top", rotation=90, fontsize=9, color=INK)
# pin 1 marker, as on the silkscreen
ax.add_patch(Polygon([(1.45, 1.85), (1.85, 1.85), (1.85, 1.45)], fc=INK, ec="none", zorder=2))
ax.text(1.95, 1.82, "pin 1 mark", fontsize=7.5, color=MUTE, va="center")


def dim(c0, c1, start, at, text, horizontal=True):
    """Dimension between coordinates c0 and c1. Extension lines run from
    `start` to the dimension line at `at` (y values if horizontal, else x)."""
    kw = dict(color=MUTE, lw=0.6, zorder=0)
    if horizontal:
        for c in (c0, c1): ax.plot([c, c], [start, at], **kw)
        a, b = (c0, at), (c1, at)
        tx, ty, rot, va, ha = (c0 + c1) / 2, at + 0.07, 0, "top", "center"
    else:
        for c in (c0, c1): ax.plot([start, at], [c, c], **kw)
        a, b = (at, c0), (at, c1)
        tx, ty, rot, va, ha = at + 0.07, (c0 + c1) / 2, 90, "center", "left"
    ax.annotate("", a, b, arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=0.8, shrinkA=0, shrinkB=0))
    ax.text(tx, ty, text, fontsize=8.5, color=INK, ha=ha, va=va, rotation=rot)

dim(-0.5, 0.0, 2.80, 3.05, "0.5")                                # pitch, bottom row
dim(0.0, 1.05, 2.80, 3.05, "1.05")                               # centre to right column
ax.plot([1.05, 1.05], [1.25, 2.80], color=MUTE, lw=0.6, zorder=0)
ax.text(0.28, 3.45, "centre to the left and right columns", fontsize=7.5, color=MUTE, ha="center", va="top")
dim(-0.5, 0.5, -2.75, -3.05, "2 x 0.5 = 1.0")                    # top row
dim(-1.175, -0.925, -1.25, -3.55, "0.25")                        # pad size
dim(-0.5, 0.0, 2.75, 3.15, "0.5", False)                         # pitch, right column
dim(-1.0, 1.0, 2.75, 3.65, "4 x 0.5 = 2.0", False)               # right column, corner to corner
dim(-1.05, 1.05, -2.85, -3.35, "", False)                        # row to row
ax.text(-3.45, 0, "2.1 between the top and bottom rows", fontsize=8.5, color=INK,
        ha="right", va="center", rotation=90)

ax.text(-4.35, -4.80, "BGT24LTR11N16 footprint, top view, as stored in the KiCad file",
        fontsize=12, weight="bold", color=INK, va="top")
ax.text(-4.35, -4.52, "Orientation of datasheet Figure 2: pin 1 bottom right, TX left, RX right. Dimensions in mm.\n"
        "Columns (pins 1 to 5 and 9 to 13): x = +/-1.05, y = 0, +/-0.5, +/-1.0.   "
        "Rows (pins 6 to 8 and 14 to 16): y = +/-1.05, x = 0, +/-0.5.",
        fontsize=8.5, color=MUTE, va="top", linespacing=1.5)
status = "file matches the datasheet-derived table" if not problems else f"{len(problems)} MISMATCH(ES), see console"
ax.text(-4.35, -3.98, f"Automatic check: {status}", fontsize=8.5, va="top",
        color="#1A7F37" if not problems else "#CF222E")
handles = [Rectangle((0, 0), 1, 1, fc=RF), Rectangle((0, 0), 1, 1, fc=CU), Rectangle((0, 0), 1, 1, fc=GND),
           Rectangle((0, 0), 1, 1, fc="none", ec=PST), Rectangle((0, 0), 1, 1, fc="none", ec="#C24FB0", ls="--"),
           Rectangle((0, 0), 1, 1, fc="#F3F5F7", ec=MUTE)]
ax.legend(handles, ["RF pad", "signal or supply pad", "VEE (ground) pad", "stencil aperture",
                    "courtyard", "package body, 2.4 x 2.4"], loc="lower left", fontsize=8,
          frameon=False, ncol=3, bbox_to_anchor=(0.0, 0.0))

ax.set_xlim(-4.45, 4.45); ax.set_ylim(4.45, -4.95)      # y grows downward, as in KiCad
ax.set_aspect("equal"); ax.axis("off")
fig.savefig(OUT, bbox_inches="tight", facecolor="white")
print("wrote", OUT.relative_to(ROOT))
sys.exit(1 if problems else 0)
