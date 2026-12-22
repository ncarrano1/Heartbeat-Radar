"""First draft of the board: 45 x 57.5 mm, four layers, through vias only.

Run from the repository root with KiCad's own Python (see board_tools.py):
  <kicad python> scripts/kicad/board.py [--force]
Without --force an existing board is left alone and only checked with KiCad's
DRC, including the comparison against the schematic. --force redraws the whole
board from this file and discards anything edited in KiCad.

Layers:  F.Cu    parts, RF, most signals      (0.2104 mm FR-4 below it)
         In1.Cu  solid ground
         In2.Cu  supply rails
         B.Cu    ground, and the tracks that have to cross something
"""
import math
import sys
from board_tools import Board, PCB, drc
from board_tools_lite import BOARD_SIZE
from rf_design import DESIGN as RF       # first-cut FR-4 dimensions of the RF copper (rev 0.2)
import patch_footprint


def report():
    """Run KiCad's DRC with schematic parity and print what it finds."""
    r = drc()
    electrical = [v for v in r["violations"] if not v["type"].startswith("silk")]
    print(f"DRC: {len(electrical)} violations, {len(r['violations']) - len(electrical)} silkscreen warnings, "
          f"{len(r['unconnected'])} unconnected items, {len(r['parity'])} differences from the schematic")
    for v in electrical + r["unconnected"] + r["parity"]:
        print("  ", v["type"], "-", v.get("description", ""))
    return len(electrical) + len(r["unconnected"]) + len(r["parity"])


if PCB.exists() and "(footprint" in PCB.read_text() and "--force" not in sys.argv and "--pads" not in sys.argv:
    # The board may have been edited in KiCad since it was drafted. Leave it alone and check it.
    print(f"{PCB.name} exists and was left as it is (use --force for a fresh draft)")
    sys.exit(1 if report() else 0)

W, H = BOARD_SIZE                  # 45 x 57.5 mm: the height puts the USB-C connector's face flush with the bottom edge
# JLCPCB's standard four-layer stack JLC04121H-7628: 7628 prepreg under each outer layer, 0.5 oz
# inner copper, a 0.6 mm core. 1.1212 mm in all. Er as JLCPCB gives it; the RF design assumes 4.3
# at 24 GHz (rf_design.py).
THICKNESS = 0.035 + 0.2104 + 0.0152 + 0.6 + 0.0152 + 0.2104 + 0.035
STACKUP = '''		(stackup
			(layer "F.SilkS" (type "Top Silk Screen"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "prepreg") (thickness 0.2104) (material "FR4") (epsilon_r 4.4) (loss_tangent 0.02))
			(layer "In1.Cu" (type "copper") (thickness 0.0152))
			(layer "dielectric 2" (type "core") (thickness 0.6) (material "FR4") (epsilon_r 4.6) (loss_tangent 0.02))
			(layer "In2.Cu" (type "copper") (thickness 0.0152))
			(layer "dielectric 3" (type "prepreg") (thickness 0.2104) (material "FR4") (epsilon_r 4.4) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen"))
			(copper_finish "ENIG")
			(dielectric_constraints no)
		)
'''

patch_footprint.write()                  # the patch footprint follows rf_design.py too
b = Board(W, H, THICKNESS)
b.rules(classes={"Power": (0.15, 0.4), "RF": (0.15, RF["w50"])},
        members={"Power": ["+5V", "+3V3_RF", "+3V3_A", "+3V3_D", "VBUS", "GND", "VCC_DIV", "VDDA"],
                 "RF": ["RF_TX", "RF_RX"]})
b.outline(radius=4.0)                    # corners rounded about the mounting holes, which are 4 mm in
for i, (x, y) in enumerate([(4, 4), (W - 4, 4), (4, H - 4), (W - 4, H - 4)], 1):
    b.hole(f"H{i}", x, y)

# ---- placement ---------------------------------------------------------------
CX, CY = 22.5, 17.0                      # transceiver centre; patches 9 mm either side
Y_PATCH = CY - 4.0 - RF["patch"]["L"] / 2  # each patch's near edge 4.0 mm from the line it comes off
PLACE = {
    # RF: transceiver turned 180 degrees so RX is on the left, TX on the right, IF pins face down
    "U5": (CX, CY, 180), "AE2": (CX - 9, Y_PATCH, 0), "AE1": (CX + 9, Y_PATCH, 0),
    # above the transceiver: supply decoupling, tuning links (R4 and R5 share the V_TUNE pad)
    "C9": (20.7, 14.3, "E"), "R4": (23.2, 13.5, "E"), "R5": (24.85, 13.5, "E"), "C11": (24.025, 11.8, "S"),
    "R3": (25.4, 15.1, "W"), "TP6": (21.4, 11.5, 0),
    # below it: divider supply and its switch, divider output
    "C10": (23.7, 19.43, "N"), "R10": (25.6, 22.6, "W"),
    "Q1": (27.0, 20.4, 180), "R8": (30.1, 19.6, "E"), "C13": (30.1, 21.2, "E"), "R9": (30.1, 22.8, "W"),
    # baseband: I channel on the right, Q on the left, buffer between, reference below, then the ADC
    "U6": (17.0, 26.5, 180),
    "R11": (22.0, 22.83, "N"), "C14": (22.0, 25.85, "N"), "TP7": (20.0, 21.4, 0),
    "R13": (11.0, 22.83, "N"), "C16": (11.0, 25.85, "N"), "TP9": (9.0, 21.4, 0),
    "R12": (22.0, 30.2, "N"), "C15": (22.0, 33.2, "N"), "TP8": (23.9, 30.2, 0),
    "R14": (11.0, 30.2, "N"), "C17": (11.0, 33.2, "N"), "TP10": (11.6, 35.9, 0),
    "C23": (12.5, 28.9, "N"),
    "R15": (14.0, 31.3, "N"), "R16": (15.7, 31.3, "S"), "R17": (17.4, 31.3, "N"), "R19": (17.4, 32.95, "S"),
    "R18": (19.6, 32.1, "N"), "C18": (14.4, 35.0, "E"), "C19": (19.6, 35.0, "W"), "TP11": (17.0, 35.1, 0),
    "U7": (17.0, 40.2, 270),
    "C20": (22.1, 36.9, "W"), "C21": (22.1, 42.8, "W"), "C22": (19.0, 45.9, "N"),
    "R20": (26.6, 35.9, "E"), "R21": (26.6, 37.5, "E"),
    # microcontroller, turned so the SPI and DAC pins face the ADC, USB and SWD face down, crystal up
    "U8": (34.5, 34.0, 270),
    "Y1": (35.5, 27.2, "W"), "C31": (31.9, 27.2, "E"), "C30": (39.1, 27.2, "W"),
    "C28": (33.425, 29.2, "E"), "C27": (28.9, 28.7, "E"), "R22": (29.6, 26.15, "S"),
    "C25": (38.2, 29.6, "W"), "R23": (39.2, 32.75, "E"), "C24": (25.4, 39.6, "E"),
    "C26": (32.1, 38.9, "N"), "R24": (32.4, 41.2, "E"),
    "R6": (29.8, 32.75, "E"), "C12": (27.4, 33.55, "N"), "R7": (25.0, 32.75, "E"),
    "J2": (39.3, 44.2, 0), "R25": (33.0, 46.6, "E"), "C29": (37.35, 38.9, "S"),
    # power, along the bottom edge
    "J1": (22.5, 53.6, 0), "U1": (22.5, 46.2, 90),
    "R1": (16.2, 46.4, "E"), "R2": (26.6, 45.2, "W"), "C1": (27.0, 47.9, "W"),
    "R26": (29.4, 47.5, "N"), "C2": (31.0, 49.4, "N"), "TP1": (32.9, 49.6, 0),
    "U3": (11.5, 49.0, 0), "C5": (8.5, 48.8, "S"), "C6": (15.2, 48.05, "W"), "TP3": (15.4, 50.0, 0),
    "U2": (11.5, 53.8, 0), "C3": (8.5, 53.6, "N"), "C4": (15.2, 52.85, "W"), "TP2": (15.4, 54.9, 0),
    "U4": (34.6, 52.8, 0), "C7": (31.6, 52.7, "N"), "C8": (35.9, 49.45, "S"), "TP4": (38.4, 49.2, 0),
    "TP5": (9.0, 45.6, 0),
}
for ref, (x, y, rot) in PLACE.items():
    if isinstance(rot, str): b.place(ref, x, y, pad1=rot)
    else: b.place(ref, x, y, rot)
missing = sorted(set(b.parts) - set(PLACE))
assert not missing, f"not placed: {missing}"


# ==== RF copper ================================================================
# Infineon's matching structures (UG133248 Fig. 13) and isolation stubs (Fig. 17), moved from
# 0.254 mm RO4350B to 0.2104 mm FR-4 by keeping each section's impedance and electrical length,
# and patches sized for FR-4: all from rf_design.py, first cut, not yet checked in Momentum.
# The chip is turned 180 degrees, so RX runs to the left and TX to the right. Each structure
# starts 1.20 mm from the chip centre, where the outer edge of Infineon's 0.3 mm pad is; from
# 0.925 mm (inside the chip's pad) to there it keeps the taper's starting width.
SMALL = dict(size=0.4, drill=0.2)        # the smallest through via, used around the transceiver
Y = CY
X_LAND = 1.20


def match_outline(sgn, sections):
    """Outline of a matching structure leaving the chip towards sgn (+1 right, -1 left), and where it ends."""
    lt, w0, w1 = RF["taper"]
    top = [(0.925, w0 / 2), (X_LAND, w0 / 2), (X_LAND + lt, w1 / 2)]
    x = X_LAND + lt
    for l, w in sections:
        if abs(top[-1][1] - w / 2) > 1e-9:
            top.append((x, w / 2))
        x += l
        top.append((x, w / 2))
    pts = top + [(px, -hy) for px, hy in reversed(top)]
    return [(round(CX + sgn * px, 4), round(Y + hy, 4)) for px, hy in pts], x


# 50 ohm lines, with a mitred corner where each turns up to its patch (Douville and James).
W50 = RF["w50"]
h50 = W50 / 2
leg = 2 * (0.52 + 0.65 * math.exp(-1.35 * W50 / RF["substrate"]["h"])) * W50   # cut along each outer edge
for sgn, pin, ant, side in ((-1, "U5.3", "AE2.1", "RX"), (+1, "U5.11", "AE1.1", "TX")):
    outline, x_end = match_outline(sgn, RF["match"][side])
    b.poly(pin, outline)
    xa = CX + sgn * 9.0                                   # patch axis
    b.track(pin, [(CX + sgn * (x_end - 0.1), Y), (xa - sgn * 0.6, Y)], W50)
    b.poly(pin, [(xa - sgn * 0.7, Y - h50), (xa - sgn * h50, Y - h50), (xa - sgn * h50, Y - 0.7),
                 (xa + sgn * h50, Y - 0.7), (xa + sgn * h50, round(Y + h50 - leg, 4)),
                 (round(xa + sgn * (h50 - leg), 4), Y + h50), (xa - sgn * 0.7, Y + h50)])
    b.track(pin, [(xa, Y - 0.6), ant], W50)

# Isolation stubs at the two ground pins beside TX (UG133248 Fig. 17): a grounded line leaving
# the pad at 19.65 degrees, drawn in Infineon's frame and then turned onto the pad. The pad
# end (SQ) keeps Infineon's shape; the line's width and length are the FR-4 ones.
TH = math.atan2(0.10, 0.28)
PADC = (0.351, 0.281)                                     # centre of the 0.3 mm pad in Infineon's drawing
SQ = [(0.26, 0.09), (0.26 + 0.3 * math.cos(TH), 0.09 + 0.3 * math.sin(TH)),
      (0.16 + 0.3 * math.cos(TH), 0.37 + 0.3 * math.sin(TH)), (0.16, 0.37)]
YS = 0.17                                                 # the stub's axis, where its via sits
LS, WS = RF["stub"]["l"], RF["stub"]["w"]
STUB = [(-LS, YS - WS / 2), (0.0, YS - WS / 2)] + SQ + [(0.0, YS + WS / 2), (-LS, YS + WS / 2)]
def stub_point(p, pad, up):
    x, y = p[0] - PADC[0], p[1] - PADC[1]
    vx = x * math.cos(-TH) - y * math.sin(-TH); vy = x * math.sin(-TH) + y * math.cos(-TH)
    px, py = b.pad(pad)
    return (round(px - vx, 4), round(py + (-vy if up else vy), 4))
for pad, up in (("U5.12", True), ("U5.10", False)):
    b.poly(pad, [stub_point(q, pad, up) for q in STUB])
    b.via(pad, stub_point((-LS, YS), pad, up), **SMALL)

# Ground for the transceiver: four vias in the exposed pad, one beside each RX-side ground pin.
for dx in (-0.375, 0.375):
    for dy in (-0.375, 0.375):
        b.via("U5.17", (CX + dx, CY + dy), **SMALL)
for pad, dy in (("U5.2", -0.58), ("U5.4", 0.58)):
    x, y = b.pad(pad)
    b.track(pad, [pad, (CX - 1.5, CY + dy)], 0.25); b.via(pad, (CX - 1.5, CY + dy), **SMALL)


# ==== planes ===================================================================
FULL = [(0.3, 0.3), (W - 0.3, 0.3), (W - 0.3, H - 0.3), (0.3, H - 0.3)]
b.zone("GND", "GND", FULL)                       # In1: unbroken ground, 0.254 mm under the top layer
b.zone("GND", "B", FULL)                         # bottom: ground around the few tracks there
# In2: one area per rail.
b.zone("+3V3_RF", "PWR", [(1.5, 12.5), (33.5, 12.5), (33.5, 21.0), (7.5, 21.0), (7.5, 51.6), (1.5, 51.6)])
# The boundary between +3V3_A and +3V3_D runs under the ADC body (y = 38.6 to 39.2): the analog
# pins are over +3V3_A, the digital pins and the whole ADC bus on the bottom layer are under
# +3V3_D, so no bus track crosses a gap in its nearest plane. +3V3_A reaches its regulator by
# the strip down the left of the ADC.
b.zone("+3V3_A", "PWR", [(8.0, 21.6), (32.0, 21.6), (32.0, 26.6), (23.3, 26.6), (23.3, 38.6), (12.6, 38.6),
                         (12.6, 46.7), (17.6, 46.7), (17.6, 50.6), (8.0, 50.6)])
b.zone("+3V3_D", "PWR", [(23.9, 27.2), (43.5, 27.2), (43.5, H - 0.7), (34.9, H - 0.7), (34.9, 46.1), (13.2, 46.1),
                         (13.2, 39.2), (23.9, 39.2)])
b.zone("+5V", "PWR", [(18.2, 46.7), (34.3, 46.7), (34.3, H - 0.7), (8.0, H - 0.7), (8.0, 51.2), (18.2, 51.2)])

T, P = 0.2, 0.3                                  # signal and supply track widths

# ==== transceiver surroundings =================================================
# supply: pins 1 and 16 to C9, one via down to the radar rail
b.track("U5.1", ["U5.1", (21.45, 15.45), "C9.1"], 0.25)
b.track("U5.16", ["U5.16", (22.0, 15.45), (21.6, 15.05), "C9.1"], 0.25)
b.stub_via("C9.1", 0.0, -0.85, P, **SMALL)
b.stub_via("C9.2", -0.75, 0.0, P, **SMALL)
# tuning: V_PTAT through R4 to the V_TUNE pad that R4 and R5 share, C11 and TP6 on that node
b.track("U5.15", ["U5.15", (22.5, 14.2), "R4.2"], T)
b.track("U5.14", ["U5.14", (23.0, 14.9), (23.7, 14.2), "R4.1"], T)
b.track("R4.1", ["R4.1", "C11.1"], T)
b.track("C11.1", ["C11.1", (22.2, 12.28), "TP6.1"], T)
b.stub_via("C11.2", 0.8, 0.0, P, **SMALL)
b.track("U5.13", ["U5.13", (23.55, 15.7), (24.05, 15.2), "R3.1"], T)
b.stub_via("R3.2", 0.8, 0.0, P, **SMALL)
# divider supply: pin 9, C10, and on to the drain of Q1
b.track("U5.9", ["U5.9", (23.55, 18.5), "C10.1"], 0.25)
b.track("C10.1", ["C10.1", (25.3, 18.95), (26.11, 19.8), "Q1.3"], P)
b.stub_via("C10.2", 0.85, 0.1, P, **SMALL)
# switch: gate network, source to the radar rail
b.track("Q1.1", ["Q1.1", (28.6, 21.2), "C13.2"], T)
b.track("C13.2", ["C13.2", "R8.2"], T)
b.track("C13.2", ["C13.2", (29.27, 22.3), "R9.1"], T)
b.track("Q1.2", ["Q1.2", (27.89, 18.95)], P); b.via("Q1.2", (27.89, 18.95))
b.track("R8.1", ["R8.1", "C13.1"], P)
b.stub_via("R8.1", 0.95, 0.4, P)
# divider output through R10
b.track("U5.8", ["U5.8", (23.0, 20.6), (24.0, 21.6), (24.0, 22.2), "R10.1"], T)
# I and Q outputs, each with its test point
b.track("U5.7", ["U5.7", (22.5, 19.2), (22.0, 19.7), "R11.1"], T)
b.track("R11.1", ["R11.1", (20.6, 21.7), "TP7.1"], T)
b.track("U5.6", ["U5.6", (22.0, 18.45), (21.3, 19.15), (21.3, 20.0), (20.9, 20.4), (9.8, 20.4), "TP9.1"], T)
b.track("R13.1", [(11.0, 20.4), "R13.1"], T)
# TX_ON: down to a via, then under the baseband on the bottom layer to PA3
b.track("U5.5", ["U5.5", (21.45, 18.4), (20.9, 18.95), (20.6, 19.25)], T)
b.via("U5.5", (20.6, 19.25), **SMALL)
b.track("U5.5", [(20.6, 19.25), (20.6, 23.2), (21.3, 23.9), (24.9, 23.9), (25.6, 24.6)], T, "B")
b.via("U5.5", (25.6, 24.6), **SMALL)
b.track("U8.9", [(25.6, 24.6), (25.6, 29.45), (27.9, 31.75), (31.1, 31.75), (31.6, 32.25), "U8.9"], T)
# divider output to PA0, on top all the way
b.track("U8.6", ["U8.6", (33.75, 29.95), (28.0, 29.95), (26.8, 28.75), (26.8, 24.0), (26.43, 23.6), "R10.2"], T)
# DIV_PWR_N from PB6: around the right of the microcontroller and back along its top
b.track("U8.29", ["U8.29", (41.0, 33.75), (41.0, 24.6), (32.2, 24.6), (31.6, 24.0), (31.2, 23.6), "R9.2"], T)
# DAC tuning path: PA4, R6, C12, R7, then under the TX line on the bottom layer to R5
b.track("U8.10", ["U8.10", "R6.1"], T)
b.track("R6.2", ["R6.2", "C12.1", "R7.1"], T)
b.stub_via("C12.2", -0.95, 0.0, P)
b.track("R7.2", ["R7.2", (24.18, 31.75)], T); b.via("R7.2", (24.18, 31.75), **SMALL)
# The crossing is kept away from the matching structure: it passes at a right angle under the
# plain 50 ohm line, past the end of the last matching section and 1.4 mm before the corner. A ground via on each side of the track, 0.9 mm above and below the line, ties In1
# and the bottom ground together there.
XC = 29.4
b.track("R7.2", [(24.18, 31.75), (24.18, 27.82), (XC, 22.6), (XC, 14.7), (27.9, 14.7), (27.2, 14.0), (27.2, 13.5)], T, "B")
b.via("R5.1", (27.2, 13.5), **SMALL); b.track("R5.1", ["R5.1", (27.2, 13.5)], T)
for vx in (XC - 0.75, XC + 0.75):
    for vy in (15.5, 18.5):
        b.via("GND", (vx, vy))

# ==== baseband =================================================================
# I channel, to the right of the buffer
b.track("R11.2", ["R11.2", "C14.1"], T)
b.track("U6.3", ["C14.1", (21.1, 25.86), "U6.3"], T)
b.track("U6.1", ["U6.1", "U6.2"], T)                                   # unity gain: output to the inverting input
b.track("U6.1", ["U6.1", (21.1, 28.41), (21.1, 28.98), "R12.1"], T)
b.track("R12.2", ["R12.2", "C15.1"], T)
b.track("R12.2", ["R12.2", (22.5, 31.02), (23.3, 30.2), "TP8.1"], T)
b.track("U7.3", ["C15.1", (21.6, 32.43), (21.2, 32.83), (21.2, 35.9), (21.05, 36.05), (18.9, 36.05), (18.625, 36.3), "U7.3"], T)   # AIN0P
b.stub_via("C14.2", 0.95, 0.0, P); b.stub_via("C15.2", 0.95, 0.0, P)
# Q channel, to the left
b.track("R13.2", ["R13.2", "C16.1"], T)
b.track("U6.5", ["C16.1", (12.9, 25.075), (13.38, 24.59), "U6.5"], T)
b.track("U6.7", ["U6.7", "U6.6"], T)
b.track("U6.7", ["U6.7", (11.75, 27.14), (11.75, 28.6), (11.4, 29.0), "R14.1"], T)
b.track("R14.2", ["R14.2", "C17.1"], T)
b.track("U7.6", ["C17.1", (12.0, 32.43), (12.0, 35.5), "TP10.1"], T)
b.track("U7.6", [(12.0, 35.5), (12.8, 36.3), (16.675, 36.3), "U7.6"], T)                                         # AIN1P
b.stub_via("C16.2", -0.95, 0.0, P); b.stub_via("C17.2", -0.95, 0.0, P)
# buffer supply: C23 beside pin 8, the rail and ground vias under the package
b.track("U6.8", ["C23.1", (13.2, 28.41), "U6.8", (16.2, 28.41)], P); b.via("U6.8", (16.2, 28.41))
b.track("U6.4", ["U6.4", (17.8, 24.59)], P); b.via("U6.4", (17.8, 24.59))
b.stub_via("C23.2", 0.0, 0.95, P)
# reference node
b.track("R15.2", ["R15.2", "R16.1"], T)
b.track("R16.1", ["R16.1", (16.55, 31.3), "R17.1"], T)
b.stub_via("R15.1", 0.0, -0.9, P); b.stub_via("R16.2", 0.0, -0.9, P)
b.track("R17.2", ["R17.2", (16.6, 32.12), (16.6, 33.7), (15.9, 34.4), (15.58, 34.72), "C18.1"], T)
b.track("TP11.1", ["C18.1", "TP11.1", "C19.1"], T)
b.track("U7.4", ["TP11.1", (17.65, 35.6), (17.65, 36.4), "U7.4"], T)
b.track("U7.5", ["U7.4", "U7.5"], 0.25)
b.stub_via("C18.2", 0.0, -0.95, P); b.stub_via("C19.2", 0.0, -0.95, P)
b.track("R18.2", ["R18.2", (19.6, 33.77), "R19.1"], T)
# REF_DAC from PA5: a via at each end and a track on In2 between them. The track runs in the
# gap that already separates +3V3_A from +3V3_D (y = 26.9, then x = 23.6), so it adds no slot
# under the ADC bus. Its first stretch, up x = 31.1, has no bottom-layer track crossing it.
b.track("U8.11", ["U8.11", (31.45, 33.25)], T); b.via("U8.11", (31.45, 33.25), **SMALL)
b.track("U8.11", [(31.45, 33.25), (31.1, 32.9), (31.1, 26.9), (23.6, 26.9), (23.6, 31.0), (23.3, 31.28), (20.7, 31.28)], T, "PWR")
b.via("R18.1", (20.7, 31.28), **SMALL); b.track("R18.1", [(20.7, 31.28), "R18.1"], T)
# ADC supplies and ground
b.track("U7.1", ["U7.1", (19.925, 36.9), "C20.1"], P); b.stub_via("C20.1", 0.0, 1.05, P, **SMALL)
b.stub_via("C20.2", 0.95, 0.0, P)
b.track("U7.2", ["U7.2", (19.275, 38.75)], 0.25); b.via("U7.2", (19.275, 38.75), **SMALL)       # under the package
b.track("U7.20", ["U7.20", "C21.1"], P); b.stub_via("C21.1", -0.35, 0.95, P)
b.stub_via("C21.2", 0.975, 0.25, P)
b.track("U7.19", ["U7.19", (19.275, 43.95), (19.75, 44.45), (20.2, 44.45)], 0.25); b.via("U7.19", (20.2, 44.45), **SMALL)
b.track("U7.18", ["U7.18", (18.625, 44.5), "C22.1"], T); b.stub_via("C22.2", -0.95, 0.0, P)

# ADC to microcontroller: seven tracks on the bottom layer. Each leaves U7 from a
# via under its pin, runs east under the ADC on its own row, then north to its pin.
BUS = [  # U7 pin, U7 via y, row y, column x, microcontroller pin, via beside that pin
    ("U7.11", 44.45, 40.0, 28.3, "U8.8",  (28.3, 31.05)),    # SYNC/RESET, PA2
    ("U7.12", 45.25, 40.4, 28.9, "U8.14", (28.9, 34.75)),    # CS, PB0
    ("U7.13", 44.45, 40.8, 29.5, "U8.15", (29.5, 35.25)),    # DRDY, PB1
    ("U7.14", 45.25, 41.2, 30.2, "U8.7",  (30.2, 30.5)),     # SCLK, PA1
    ("U7.15", 44.45, 41.6, 30.9, "U8.12", (30.9, 33.75)),    # DOUT, PA6
    ("U7.16", 45.25, 42.0, 31.4, "U8.13", (31.4, 34.25)),    # DIN, PA7
    ("U7.17", 44.45, 42.4, 31.9, "R24.2", (31.9, 42.15)),    # CLK, from R24
]
for adc, vy, row, col, mcu, mvia in BUS:
    x, y = b.pad(adc)
    b.track(adc, [adc, (x, vy)], T); b.via(adc, (x, vy), **SMALL)
    b.track(adc, [(x, vy), (x, row), (col, row), mvia], T, "B")
    b.via(adc, mvia, **SMALL)
b.track("U8.8", ["U8.8", (32.75, 31.05), (28.3, 31.05)], T)
b.track("U8.7", ["U8.7", (33.25, 30.5), (30.2, 30.5)], T)
b.track("U8.12", ["U8.12", (30.9, 33.75)], T)
b.track("U8.13", ["U8.13", (31.4, 34.25)], T)
b.track("U8.14", ["U8.14", (28.9, 34.75)], T)
b.track("U8.15", ["U8.15", (29.5, 35.25)], T)
b.track("R24.2", ["R24.2", (31.9, 41.6), (31.9, 42.15)], T)
b.track("U8.18", ["U8.18", (33.25, 40.8), "R24.1"], T)                  # PA8, clock, to R24
# pull-ups R20 (chip select) and R21 (SYNC/RESET), tapped off the bus columns
b.track("R20.1", ["R20.1", (28.9, 35.9)], T); b.via("R20.1", (28.9, 35.9), **SMALL)
b.track("R21.1", ["R21.1", (28.3, 37.5)], T); b.via("R21.1", (28.3, 37.5), **SMALL)
b.track("R20.2", ["R20.2", "R21.2"], P); b.stub_via("R20.2", -0.95, 0.0, P)

# ==== microcontroller ==========================================================
b.track("U8.5", ["U8.5", (34.25, 29.7), "C28.1"], 0.25)                 # VDDA
b.track("C28.1", ["C28.1", (33.95, 28.7), (33.6, 28.35), (30.4, 28.35), "C27.1"], 0.2)
b.track("C27.1", ["C27.1", "R22.1"], 0.25)
b.stub_via("R22.2", -0.9, 0.0, P)                                       # R22 from the analog rail
b.stub_via("C28.2", -0.9, 0.0, P, **SMALL); b.stub_via("C27.2", 0.0, -0.95, P)
b.track("U8.3", ["U8.3", (35.25, 29.0), (34.7, 28.45), (34.6, 28.0), "Y1.1"], T)     # 32.768 kHz crystal
b.track("U8.2", ["U8.2", (35.75, 29.0), (36.3, 28.45), (36.4, 28.0), "Y1.2"], T)
b.track("C31.1", ["C31.1", "Y1.1"], T); b.track("C30.1", ["C30.1", "Y1.2"], T)
b.stub_via("C31.2", 0.0, -0.95, P); b.stub_via("C30.2", 0.0, -0.95, P)
b.track("U8.1", ["U8.1", (36.25, 30.6), (36.9, 29.95), "C25.1"], 0.25)  # VDD pins and their capacitors
b.stub_via("C25.1", 0.0, 1.1, P); b.stub_via("C25.2", 0.95, 0.0, P)
b.track("U8.17", ["U8.17", (32.75, 37.3), (32.35, 37.7), "C26.1"], 0.25)
b.stub_via("C26.1", 0.65, 0.0, P, **SMALL); b.stub_via("C26.2", 0.65, 0.0, P, **SMALL)
b.stub_via("C24.1", 0.0, -0.95, P); b.stub_via("C24.2", 0.0, -0.95, P)
for dx, dy in ((0, 0), (-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
    b.via("U8.33", (34.5 + dx, 34.0 + dy), **SMALL)                     # ground under the microcontroller
b.track("U8.16", ["U8.16", (33.1, 35.75)], T); b.track("U8.32", ["U8.32", (35.9, 32.25)], T)   # VSS pins into the ground pad
b.track("U8.31", ["U8.31", "R23.2"], T); b.stub_via("R23.1", 0.0, -0.95, P)        # BOOT0 held low
# reset: a via beside the pin, round the right of the chip on the bottom layer, up at C29 and J2
b.track("U8.4", ["U8.4", (34.75, 30.5)], T); b.via("U8.4", (34.75, 30.5), **SMALL)
b.track("U8.4", [(34.75, 30.5), (35.35, 29.9), (38.9, 29.9), (38.9, 40.0)], T, "B")
b.via("C29.1", (38.9, 40.0), **SMALL)
b.track("C29.1", [(38.9, 40.0), (38.3, 40.0), "C29.1", "J2.1"], T)
b.stub_via("C29.2", 0.95, 0.0, P, **SMALL)
# SWD: clock round the top of the header, data round the bottom
b.track("U8.24", ["U8.24", (36.25, 37.3), (43.2, 37.3), (43.2, 41.66), "J2.2"], T)
b.track("U8.23", ["U8.23", (35.75, 47.75), (43.2, 47.75), (43.2, 42.93), "J2.4"], T)
b.track("J2.7", ["J2.7", "J2.8"], P)
b.track("J2.7", [(39.3, 45.47), (39.3, 46.1)], P); b.via("J2.7", (39.3, 46.1), **SMALL)
b.track("J2.7", [(39.3, 46.1), (39.3, 47.3), (35.6, 47.3), (34.9, 46.6)], P, "B")
b.via("R25.1", (34.9, 46.6), **SMALL); b.track("R25.1", [(34.9, 46.6), "R25.1"], P)
b.stub_via("R25.2", 0.0, -0.95, P)
b.track("J2.5", ["J2.5", (39.3, 44.2), "J2.6"], P); b.via("J2.5", (39.3, 44.2), **SMALL)   # ground, between the two pad columns

# ==== USB ======================================================================
# D- pins B7 and A7 joined on the bottom layer, D+ pins A6 and B6 joined on top
b.track("J1.B7", ["J1.B7", (21.75, 49.0), (21.65, 48.1), "U1.1"], T)
b.via("J1.B7", (21.75, 49.0), **SMALL); b.via("J1.A7", (22.75, 49.0), **SMALL)
b.track("J1.A7", ["J1.A7", (22.75, 49.0)], T)
b.track("J1.A7", [(21.75, 49.0), (22.75, 49.0)], T, "B")
b.track("J1.A6", ["J1.A6", (22.25, 48.45), (23.25, 48.45), "J1.B6"], T)
b.track("J1.B6", [(23.25, 48.45), (23.45, 48.1), "U1.3"], T)
# through the ESD part: both pins of each line, joined under its body
b.track("U1.1", ["U1.1", "U1.6"], T); b.track("U1.3", ["U1.3", "U1.4"], T)
# and on to PA11 and PA12 as a pair, on top
b.track("U1.6", ["U1.6", (21.55, 43.7), (34.25, 43.7), (34.75, 43.2), "U8.21"], T)
b.track("U1.4", ["U1.4", (23.9, 44.3), (34.8, 44.3), (35.25, 43.85), "U8.22"], T)
b.via("U1.2", (22.5, 46.2), **SMALL); b.track("U1.2", ["U1.2", (22.5, 46.2)], T)   # ground: via under the part's body
# CC resistors: CC1 on top, CC2 by way of the bottom layer
b.track("J1.A5", ["J1.A5", (21.25, 48.45), (20.6, 47.8), (17.9, 47.8), (17.2, 47.1), "R1.1"], T)
b.track("J1.B5", ["J1.B5", (24.25, 48.3)], T); b.via("J1.B5", (24.25, 48.3), **SMALL)
b.track("J1.B5", [(24.25, 48.3), (24.25, 45.95), (25.0, 45.2)], T, "B")
b.via("R2.1", (25.0, 45.2), **SMALL); b.track("R2.1", [(25.0, 45.2), "R2.1"], T)
b.stub_via("R1.2", -0.95, 0.0, P); b.stub_via("R2.2", 0.95, 0.0, P)
# VBUS: right-hand pins to C1 and R26; left-hand pins and the ESD part by the bottom layer
b.track("J1.A9", ["J1.A9", (24.9, 48.75), (25.5, 48.75), (26.0, 48.25), "C1.1"], 0.4)
b.track("C1.1", ["C1.1", (26.225, 46.65), (28.9, 46.65), "R26.1"], 0.4)
b.track("J1.A4", ["J1.A4", (20.1, 49.05)], 0.4); b.via("J1.A4", (20.1, 49.05), size=0.45, drill=0.2)
b.via("J1.A9", (24.9, 49.05), size=0.45, drill=0.2)
b.track("VBUS", [(20.1, 49.05), (20.1, 49.9), (24.9, 49.9), (24.9, 49.05)], 0.4, "B")              # left pins to right pins, under the connector
b.via("U1.5", (22.5, 44.3), **SMALL); b.track("U1.5", [(22.5, 44.3), "U1.5"], P)                 # ESD part: via above its VBUS pad
b.via("J1.A9", (25.5, 48.75))
b.track("VBUS", [(22.5, 44.3), (25.5, 44.3), (25.95, 44.75), (25.95, 48.3), (25.5, 48.75)], 0.4, "B")
b.stub_via("C1.2", 0.1, 0.85, P, **SMALL)
b.track("J1.A1", ["J1.A1", (18.75, 50.3)], P); b.track("J1.B1", ["J1.B1", (26.25, 50.3)], P)   # ground pins to the shield pads
# 5 V after R26: bulk capacitor, test point, one via into the 5 V area on In2
b.track("R26.2", ["R26.2", (30.5, 48.625), "C2.1", (32.0, 48.7), "TP1.1"], 0.4)
b.stub_via("R26.2", 0.0, 1.0, 0.4); b.stub_via("C2.2", 0.95, 0.0, P)

# ==== regulators ===============================================================
for u, cin, cout in (("U3", "C5", "C6"), ("U2", "C3", "C4"), ("U4", "C7", "C8")):
    x1, y1 = b.pad(f"{u}.1"); x3, y3 = b.pad(f"{u}.3"); xc, yc = b.pad(f"{cin}.1")
    if u == "U3":                                                        # C5 has its 5 V pad at the bottom
        # EN comes from +3V3_D, so the analog rail starts after the digital one (STM32 supply order)
        b.track("U3.3", ["U3.3", (11.5, y3)], 0.25); b.via("U3.3", (11.5, y3))
        b.track("U3.3", [(11.5, y3), (13.15, y3 - 1.65), (13.15, 46.1), (13.8, 45.45)], 0.2, "B"); b.via("U3.3", (13.8, 45.45))
        b.track("U3.1", ["U3.1", (x1 - 0.96, y1), (x1 - 0.96, yc), "C5.1"], 0.25)
    else:
        b.track(f"{u}.1", [f"{u}.1", (xc + 0.4, y1), f"{cin}.1"], P)     # IN to its capacitor
        b.track(f"{u}.3", [f"{u}.3", (x3 - 0.96, y3), (x3 - 0.96, yc), f"{cin}.1"], 0.25)   # EN tied to IN
    b.via(f"{u}.2", (x1 + 1.14, y1 + 0.95)); b.track(f"{u}.2", [f"{u}.2", (x1 + 1.14, y1 + 0.95)], P)
    b.track(f"{u}.5", [f"{u}.5", f"{cout}.1"], 0.4)                      # OUT to its capacitor
b.stub_via("C5.1", 0.0, 1.95, P); b.track("C3.1", ["C3.1", (8.5, 51.525)], P)       # 5 V for U3 and U2
b.stub_via("C5.2", 0.0, -0.95, P); b.stub_via("C3.2", 0.0, 0.95, P)
b.stub_via("C7.1", -0.95, 0.0, P); b.stub_via("C7.2", -0.95, 0.0, P)
b.stub_via("C6.2", 0.95, 0.0, P); b.stub_via("C4.2", 0.95, 0.0, P); b.stub_via("C8.2", -0.95, 0.0, P)
b.track("C6.1", ["C6.1", (14.425, 50.0), "TP3.1"], P); b.stub_via("C6.1", -0.6, -1.0, 0.4)   # analog rail
b.track("C4.1", ["C4.1", (14.425, 54.9), "TP2.1"], P)                                        # radar rail:
b.stub_via("C4.1", -0.6, -0.95, 0.4)                                                         # a via, then the
b.track("C4.1", [(13.825, 51.9), (12.675, 50.75), (6.2, 50.75)], 0.4, "B"); b.via("C4.1", (6.2, 50.75))  # bottom layer to its In2 area
b.track("U4.5", ["C8.1", (36.9, 50.4), (38.1, 49.2), "TP4.1"], P); b.stub_via("C8.1", 1.0, 0.75, 0.4)    # digital rail
b.stub_via("TP5.1", 0.0, 0.0, P)                                                             # ground test point

# ==== ground stitching and silkscreen ==========================================
# Ground vias between In1 and the bottom layer: round the edge and on a 5 mm
# grid, wherever nothing else is in the way. The area round the patches is left
# clear except for the board edge.
EDGE = [(x, y) for x in (1.3, W - 1.3) for y in [8 + 4 * i for i in range(11)]] + \
       [(x, y) for y in (1.3,) for x in [9 + 4 * i for i in range(8)]] + \
       [(x, H - 1.3) for x in (9.0, 13.0, 31.0, 35.0)]
GRID = [(2.5 + 5 * i, 16.0 + 5 * j) for i in range(9) for j in range(8)]
n_stitch = b.stitch(EDGE + GRID)

LABELS = {"TP1": ("5V", 0.0, -1.3), "TP2": ("3V3RF", -0.5, 1.35), "TP3": ("3V3A", 0.0, 1.3), "TP4": ("3V3D", 2.3, 0.0),
          "TP5": ("GND", -2.2, 0.0), "TP6": ("VTUNE", -2.6, -1.0), "TP7": ("IFI", -1.9, 0.0), "TP8": ("AIN0", 0.0, -1.3),
          "TP9": ("IFQ", -1.9, 0.0), "TP10": ("AIN1", -2.3, 0.0), "TP11": ("REF", -1.8, -1.6)}
for tp, (text, dx, dy) in LABELS.items():
    x, y = b.pad(tp + ".1")
    b.text(text, x + dx, y + dy, 0.8)
b.text("Heartbeat Radar  rev 0.2", W / 2, 2.4, 1.0)
b.text("SWD", 39.3, 39.6, 0.8)

if "--pads" in sys.argv:                 # print pad positions, for planning the routing
    for ref in sys.argv[sys.argv.index("--pads") + 1:]:
        for pin, net in sorted(b.parts[ref]["pins"].items(), key=lambda kv: (len(kv[0]), kv[0])):
            print(f"{ref}.{pin:<3} {b.pad(ref + '.' + pin)}  {net}")

b.save(STACKUP)
print(f"{len(b.parts)} parts placed, {n_stitch} ground stitching vias")
sys.exit(1 if report() else 0)
