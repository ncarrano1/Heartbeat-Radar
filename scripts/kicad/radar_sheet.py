"""First draft of the radar sheet: BGT24LTR11N16, decoupling, VCO tuning links
and the switched divider supply.

Run from the repository root:  python scripts/kicad/radar_sheet.py [--force]
Without --force an existing sheet is left alone and only checked.
Writes hardware/radar.kicad_sch, then checks the netlist KiCad exports against
the connections listed at the bottom of this file.

Positions are in grid units of 2.54 mm. Where the values come from:
  BGT24LTR11N16 datasheet V1.33, Table 8 (pins) and Tables 1, 3, 4, 6, 7.
  UG133248 Fig. 11 and Table 3: 1 uF on VCC, VCC_DIV and the tuning node,
    16 kohm from R_TUNE to ground, and the P-MOSFET switch with 100 kohm from
    gate to source and 1 kohm in series with the gate. Infineon uses that
    switch on VCC; here the same circuit switches VCC_DIV.
  BSS209PW datasheet (2001-12-05): SOT-323, pin 1 gate, 2 source, 3 drain.
    Threshold -0.6 to -1.2 V, 900 mohm maximum at VGS = -2.5 V.
"""
import sys
from sch_writer import Sheet, check_nets

R0603, C0603 = "Resistor_SMD:R_0603_1608Metric", "Capacitor_SMD:C_0603_1608Metric"
R0402, C0402 = "Resistor_SMD:R_0402_1005Metric", "Capacitor_SMD:C_0402_1005Metric"
SHARED_PAD = "heartbeat_radar:R_0603_1608Metric_SharedPad"   # no courtyard: shares a pad with its neighbour
PATCH = "heartbeat_radar:Antenna_Patch_24GHz_Inset"
RIGHT = dict(ref_at=(2.8, -1.27), val_at=(2.8, 1.27), justify="left")     # text beside a vertical part
ABOVE_BELOW = dict(ref_at=(0, -2.3), val_at=(0, 2.3))                     # text around a horizontal part

s = Sheet("radar", comment="24 GHz transceiver, VCO tuning, divider supply switch")


def cap_to_gnd(ref, value, top, footprint=C0603):
    x, y = top
    s.sym("Device:C", ref, value, (x, y + 1.5), footprint=footprint, **RIGHT)
    s.power("GND", (x, y + 3))


def res_h(ref, value, left, footprint=R0603, **kw):
    """Horizontal resistor; returns its right-hand end."""
    x, y = left
    s.sym("Device:R_US", ref, value, (x + 1.5, y), rot=90, footprint=footprint, **ABOVE_BELOW, **kw)
    return (x + 3, y)


# ---- transceiver -------------------------------------------------------------
U = s.sym("heartbeat_radar:BGT24LTR11N16", "U5", "BGT24LTR11N16", (60, 34))
assert U["3"] == (53, 31) and U["11"] == (67, 31) and U["1"] == (59, 28) and U["10"] == (60, 40)

# Supply. Pins 1 (VCC) and 16 (VCC_PTAT) are neighbours on the package and share C9.
s.power("+3V3_RF", (59, 20), lib="heartbeat_radar")
s.wire((59, 20), U["1"])
s.wire(U["16"], (60, 26), (59, 26))
s.wire((59, 23), (55, 23))
cap_to_gnd("C9", "1uF", (55, 23), C0402)

# Ground: four VEE pins and the exposed pad.
for n in ("2", "4", "10", "12", "17"):
    s.wire(U[n], (U[n][0], 41))
s.wire((58, 41), (62, 41))
s.wire((60, 41), (60, 42))
s.power("GND", (60, 42))

# RF ports. The matching structures, lines and patches are copper in the layout.
s.wire(U["3"], (44, 31), (44, 29))
s.sym("heartbeat_radar:Antenna_Patch", "AE2", "RX patch", (44, 27), footprint=PATCH)
s.label("RF_RX", (46, 31))
s.wire(U["11"], (78, 31), (78, 29))
s.sym("heartbeat_radar:Antenna_Patch", "AE1", "TX patch", (78, 27), footprint=PATCH)
s.label("RF_TX", (69, 31))

# Control and baseband signals.
s.wire(U["5"], (50, 33)); s.hlabel("TX_ON", (50, 33), "input", rot=180)
s.wire(U["7"], (72, 33)); s.hlabel("IFI", (72, 33), "output")
s.wire(U["6"], (72, 34)); s.hlabel("IFQ", (72, 34), "output")
s.wire(U["8"], (70, 36))
end = res_h("R10", "100R", (70, 36))
s.wire(end, (76, 36)); s.hlabel("DIV_OUT", (76, 36), "output")

# ---- divider supply switch ---------------------------------------------------
# P-MOSFET, source up. The gate is pulled to the source, so the divider is off
# until the microcontroller drives DIV_PWR_N low.
Q = s.sym("Transistor_FET:Q_PMOS_GSD", "Q1", "BSS209PW", (71, 18), rot=180,
          footprint="Package_TO_SOT_SMD:SOT-323_SC-70", ref_at=(-9.5, -1.27), val_at=(-9.5, 1.27))
assert Q["2"] == (70, 16) and Q["3"] == (70, 20) and Q["1"] == (73, 18)
s.power("+3V3_RF", (70, 13), lib="heartbeat_radar")
s.wire((70, 13), Q["2"])
s.wire((70, 14), (79, 14))
s.sym("Device:R_US", "R8", "100k", (74, 15.5), footprint=R0603, **RIGHT)
s.wire((74, 17), (74, 18))
s.sym("Device:C", "C13", "100nF", (79, 15.5), footprint=C0603, **RIGHT)
s.wire((79, 17), (79, 18))
s.wire(Q["1"], (82, 18))
end = res_h("R9", "1k", (82, 18))
s.wire(end, (88, 18)); s.hlabel("DIV_PWR_N", (88, 18), "input")

s.wire(Q["3"], (70, 23), (61, 23), U["9"])
cap_to_gnd("C10", "1uF", (65, 23), C0402)
s.power("PWR_FLAG", (68, 23))
s.label("VCC_DIV", (62, 23))

# ---- VCO tuning --------------------------------------------------------------
s.wire(U["13"], (51, 37), (51, 39))
s.sym("Device:R_US", "R3", "16k", (51, 40.5), footprint=R0402, **RIGHT)
s.power("GND", (51, 42))

# Default source: V_PTAT through R4.
s.wire(U["15"], (49, 36), (49, 39), (47, 39))
s.sym("Device:R_US", "R4", "0R", (45.5, 39), rot=90, footprint=R0603, **ABOVE_BELOW)
s.wire((44, 39), (40, 39), (40, 35))

# The tuning node, with Infineon's 1 uF and a test point.
s.wire(U["14"], (34, 35))
cap_to_gnd("C11", "1uF", (36, 35), C0402)
s.sym("Connector:TestPoint", "TP6", "TestPoint", (38, 35), footprint="TestPoint:TestPoint_Pad_D1.0mm",
      ref_at=(0, -4.6), hide_value=True)
s.label("V_TUNE", (42, 35))

# Optional source: microcontroller DAC through two RC stages. The second
# stage's capacitor is C11. R5 is not fitted by default.
s.hlabel("VTUNE_DAC", (12, 35), "input", rot=180)
s.wire((12, 35), (16, 35))
end = res_h("R6", "10k", (16, 35))
s.wire(end, (25, 35))
cap_to_gnd("C12", "1uF", (22, 35))
end = res_h("R7", "10k", (25, 35))
s.wire(end, (31, 35))
res_h("R5", "0R", (31, 35), footprint=SHARED_PAD, dnp=True)

# ---- notes -------------------------------------------------------------------
s.text("24 GHz transceiver", (44, 17), 2.0, bold=True)
s.text("C9 serves VCC and VCC_PTAT, which are neighbouring pins.\n"
       "VCC_PTAT at 3.3 V also selects divide by 8192 (about 2.95 MHz on DIV_OUT).\n"
       "TX_ON has a 98 kohm pull-up inside the chip: the transmitter is on unless driven low.\n"
       "R10 damps the edges of the 3 MHz divider output. Replace with 0 ohm if not wanted.", (40, 51))
s.text("Divider supply switch", (82, 22), 2.0, bold=True)
s.text("DIV_PWR_N low turns the divider on (19 mA typical).\n"
       "R8 keeps it off by default.\n"
       "C13 slows the turn-on, so that charging C10 does\n"
       "not pull the radar rail down.\n"
       "Circuit from UG133248 Fig. 11 (there R5, R6, Q1),\n"
       "used here on VCC_DIV.", (82, 28))
s.text("VCO tuning", (10, 24), 2.0, bold=True)
s.text("Default: R4 fitted. V_PTAT drives V_TUNE, which holds 24.05 to 24.25 GHz\n"
       "over temperature with R3 = 16 kohm (datasheet Table 4).\n"
       "Option: move the 0 ohm link from R4 to R5 and the DAC sets the frequency.\n"
       "Fit R4 or R5, never both. Their footprints share the V_TUNE pad in the layout.", (10, 29))
s.text("RF_TX and RF_RX: the matching structures, 50 ohm lines and patches are copper\n"
       "shapes in the layout (UG133248 Fig. 13), with isolation stubs at pins 10 and 12\n"
       "(Fig. 17). Both RF pins are DC grounded inside the chip.", (66, 44))

s.write(force="--force" in sys.argv)

# ---- what the sheet is supposed to connect -----------------------------------
EXPECTED = {
    "+3V3_RF": "U5.1 U5.16 C9.1 Q1.2 R8.1 C13.1",
    "GND": "U5.2 U5.4 U5.10 U5.12 U5.17 C9.2 C10.2 C11.2 C12.2 R3.2",
    "/Radar/VCC_DIV": "U5.9 C10.1 Q1.3",
    "/Radar/RF_RX": "U5.3 AE2.1",
    "/Radar/RF_TX": "U5.11 AE1.1",
    "/Radar/V_TUNE": "U5.14 C11.1 TP6.1 R4.1 R5.2",
    "Net-(U5-V_PTAT)": "U5.15 R4.2",
    "Net-(U5-R_TUNE)": "U5.13 R3.1",
    "Net-(Q1-G)": "Q1.1 R8.2 C13.2 R9.1",
    "/Radar/DIV_PWR_N": "R9.2",
    "/Radar/TX_ON": "U5.5",
    "/Radar/IFI": "U5.7",
    "/Radar/IFQ": "U5.6",
    "Net-(U5-DIV_OUT)": "U5.8 R10.1",
    "/Radar/DIV_OUT": "R10.2",
    "/Radar/VTUNE_DAC": "R6.1",
    "Net-(C12-Pad1)": "R6.2 C12.1 R7.1",
    "Net-(R5-Pad1)": "R7.2 R5.1",
}
problems = check_nets(EXPECTED)
print("\n".join("PROBLEM: " + p for p in problems) if problems else
      f"Netlist check: all {len(EXPECTED)} nets on the radar sheet connect exactly the pins intended.")
sys.exit(1 if problems else 0)
