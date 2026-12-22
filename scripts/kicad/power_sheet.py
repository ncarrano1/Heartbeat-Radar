"""First draft of the power sheet: USB-C input, 1 ohm series resistor, three LP5907-3.3.

Run from the repository root:  python scripts/kicad/power_sheet.py [--force]
Without --force an existing sheet is left alone and only checked.
Writes hardware/power.kicad_sch, then checks the netlist KiCad exports against
the connections listed at the bottom of this file.

Positions are in grid units of 2.54 mm. Design values and where they come from:
  LP5907 datasheet SNVS798Q: SOT-23-5 pins 1 IN, 2 GND, 3 EN, 4 N/C, 5 OUT.
    IN 2.2 to 5.5 V (absolute maximum 6 V). EN may be tied to IN. EN is high above 1.2 V.
    Capacitors: 0.7 uF minimum effective on IN and OUT, 10 uF maximum on OUT.
  STM32L432 datasheet DS11451, section 3.9: VDDA must stay below VDD + 0.3 V while VDD is
    below 1 V. VDDA comes from +3V3_A, so U3 is enabled by +3V3_D and starts after it.
  USB 2.0: at most 10 uF may appear on VBUS at plug-in.
  USB Type-C: a device puts 5.1 kohm from CC1 and from CC2 to ground.
  R26, 1 ohm in series with VBUS: damps the cable inductance against the input
    capacitors when the plug goes into a live port. A simple model gave 6.4 to
    6.7 V at the regulators with a ferrite bead here, and no overshoot with 1 ohm.
    About 0.12 V is lost at 118 mA, the three rails' highest total.
"""
import sys
from sch_writer import Sheet, check_nets

R0603, C0603 = "Resistor_SMD:R_0603_1608Metric", "Capacitor_SMD:C_0603_1608Metric"
RIGHT = dict(ref_at=(2.8, -1.27), val_at=(2.8, 1.27), justify="left")     # text beside a vertical part
ABOVE_BELOW = dict(ref_at=(0, -2.3), val_at=(0, 2.3))                     # text around a horizontal part

s = Sheet("power", comment="USB-C input and the three 3.3 V rails")


def cap(ref, value, top):
    """Vertical capacitor from `top` down to ground."""
    x, y = top
    s.sym("Device:C", ref, value, (x, y + 1.5), footprint=C0603, **RIGHT)
    s.power("GND", (x, y + 3))


def testpoint(ref, at):
    s.sym("Connector:TestPoint", ref, "TestPoint", at, footprint="TestPoint:TestPoint_Pad_D1.0mm",
          ref_at=(0, -4.6), hide_value=True)


# ---- USB-C connector ---------------------------------------------------------
s.text("USB-C input (USB 2.0 full speed, bus powered device)", (8, 17), 2.0, bold=True)
J = s.sym("Connector:USB_C_Receptacle_USB2.0_16P", "J1", "USB_C_Receptacle_USB2.0_16P", (15, 32),
          footprint="Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal")

# VBUS leaves upward so the CC resistors have room beside the connector.
s.wire(J["A4"], (22, 26), (22, 22), (44, 22))
s.power("VBUS", (26, 22))
s.power("PWR_FLAG", (29, 22))
cap("C1", "100nF", (33, 22))

# CC pull-downs. Without them a USB-C source does not turn VBUS on.
s.wire(J["A5"], (23, 28), (23, 26), (24, 26))
s.sym("Device:R_US", "R1", "5.1k", (25.5, 26), rot=90, footprint=R0603, **ABOVE_BELOW)
s.wire(J["B5"], (24, 29))
s.sym("Device:R_US", "R2", "5.1k", (25.5, 29), rot=90, footprint=R0603, **ABOVE_BELOW)
s.wire((27, 26), (29, 26), (29, 30))
s.wire((27, 29), (29, 29))
s.power("GND", (29, 30))

# Each data line has two connector pins (one per plug orientation); join them.
s.wire(J["A7"], (22, 31), (22, 32))
s.wire(J["B7"], (22, 32), (38, 32))
s.wire(J["A6"], (23, 33))
s.wire(J["B6"], (23, 34), (23, 33), (38, 33))

# ESD protection at the connector. Inside the part, pins 1 and 6 are one node
# and pins 3 and 4 are another. Both pins of each pair are also wired together
# here, so on the board the track runs across both pads and USB still works
# if U1 is not fitted.
U1 = s.sym("Power_Protection:USBLC6-2SC6", "U1", "USBLC6-2SC6", (40, 32),
           footprint="Package_TO_SOT_SMD:SOT-23-6", ref_at=(9.5, -10.8), val_at=(9.5, -8.3), justify="left")
assert U1["1"] == (38, 32) and U1["3"] == (38, 33)
s.power("VBUS", U1["5"])
s.power("GND", U1["2"])
s.wire((37, 32), (37, 27), (43, 27), (43, 32))     # pin 1 to pin 6, around the top
s.wire((37, 33), (37, 37), (43, 37), (43, 33))     # pin 3 to pin 4, around the bottom
s.wire(U1["6"], (48, 32)); s.hlabel("USB_D_N", (48, 32))
s.wire(U1["4"], (48, 33)); s.hlabel("USB_D_P", (48, 33))

s.nc(J["A8"]); s.nc(J["B8"])                       # SBU1, SBU2 are not used by USB 2.0

# Connector ground and shield, both straight to the ground plane.
s.wire(J["A1"], (15, 42), (15, 43))
s.wire(J["SH"], (12, 42), (27, 42))
s.power("GND", (15, 43))
s.power("PWR_FLAG", (22, 42))
testpoint("TP5", (27, 42))

# ---- series resistor and the 5 V node -----------------------------------------
s.sym("Device:R_US", "R26", "1R", (45.5, 22), rot=90, footprint=R0603, **ABOVE_BELOW)
s.wire((47, 22), (59, 22))
cap("C2", "2.2uF", (50, 22))
s.power("PWR_FLAG", (53, 22))
s.power("+5V", (56, 22))
testpoint("TP1", (59, 22))
s.text("At most 10 uF may sit on VBUS at plug-in (USB 2.0 inrush limit).\n"
       "Here: C1 + C2 + C3 + C5 + C7 = 8.9 uF nominal.\n"
       "R26 damps the plug-in spike: the regulators stand 6 V at most.", (31, 11))


# ---- three identical regulators ----------------------------------------------
def regulator(cx, cy, ref, c_in, c_out, rail, tp, title, load, enable=None):
    r = cy - 1                                     # row of the IN and OUT pins
    s.text(title, (cx - 12, r - 5), 2.0, bold=True)
    s.text(load, (cx - 12, r - 4))
    U = s.sym("Regulator_Linear:LP5907MFX-3.3", ref, "LP5907MFX-3.3", (cx, cy),
              footprint="Package_TO_SOT_SMD:SOT-23-5", fields={"MPN": "LP5907MFX-3.3/NOPB"})
    assert U["1"] == (cx - 3, r) and U["3"] == (cx - 3, cy) and U["5"] == (cx + 3, r)
    s.power("+5V", (cx - 11, r))
    s.wire((cx - 11, r), U["1"])
    cap(c_in, "2.2uF", (cx - 8, r))
    if enable:                                     # EN from another rail: this one starts after it
        s.wire(U["3"], (cx - 4, cy), (cx - 4, cy + 6), (cx - 6, cy + 6))
        s.power(enable, (cx - 6, cy + 6), lib="heartbeat_radar")
    else:
        s.wire(U["3"], (cx - 5, cy), (cx - 5, r))  # EN tied to IN: rail is always on
    s.power("GND", U["2"])
    s.wire(U["5"], (cx + 14, r))
    cap(c_out, "2.2uF", (cx + 7, r))
    s.power(rail, (cx + 11, r), lib="heartbeat_radar")
    testpoint(tp, (cx + 14, r))


regulator(86, 16, "U2", "C3", "C4", "+3V3_RF", "TP2", "Radar rail",
          "Transceiver VCC, VCC_PTAT, switched VCC_DIV. 46 mA typical, 83 mA with the divider on.")
regulator(86, 33, "U3", "C5", "C6", "+3V3_A", "TP3", "Analog rail",
          "ADC analog supply, OPA2388, reference divider. About 5 mA. Starts after +3V3_D.", enable="+3V3_D")
regulator(86, 50, "U4", "C7", "C8", "+3V3_D", "TP4", "Digital rail",
          "Microcontroller and ADC digital supply. 15 to 30 mA.")
s.text("LP5907-3.3 (datasheet SNVS798Q): input 2.2 to 5.5 V, absolute maximum 6 V.\n"
       "IN and OUT each need 0.7 uF minimum after tolerance, temperature and DC bias,\n"
       "so use 2.2 uF X7R rated 10 V or more.\n"
       "OUT may carry 10 uF at most, counting every decoupling capacitor on the rail.\n"
       "U2 and U4 have EN tied to IN, so they start when USB is plugged in. U3 is enabled by\n"
       "+3V3_D, because the STM32's VDDA (from +3V3_A) must not come up before its VDD.", (8, 55))

s.write(force="--force" in sys.argv)

# ---- what the sheet is supposed to connect -----------------------------------
EXPECTED = {
    "VBUS": "J1.A4 J1.A9 J1.B4 J1.B9 C1.1 U1.5 R26.1",
    "+5V": "R26.2 C2.1 TP1.1 U2.1 U2.3 C3.1 U3.1 C5.1 U4.1 U4.3 C7.1",
    "+3V3_RF": "U2.5 C4.1 TP2.1",
    "+3V3_A": "U3.5 C6.1 TP3.1",
    "+3V3_D": "U4.5 C8.1 TP4.1 U3.3",
    "GND": "J1.A1 J1.A12 J1.B1 J1.B12 J1.SH TP5.1 R1.2 R2.2 U1.2 C1.2 C2.2 "
           "U2.2 C3.2 C4.2 U3.2 C5.2 C6.2 U4.2 C7.2 C8.2",
    "/Power/USB_D_N": "J1.A7 J1.B7 U1.1 U1.6",  # the name changes once the root sheet wires the pin
    "/Power/USB_D_P": "J1.A6 J1.B6 U1.3 U1.4",
    "Net-(J1-CC1)": "J1.A5 R1.1",
    "Net-(J1-CC2)": "J1.B5 R2.1",
}
problems = check_nets(EXPECTED)
print("\n".join("PROBLEM: " + p for p in problems) if problems else
      f"Netlist check: all {len(EXPECTED)} nets on the power sheet connect exactly the pins intended.")
sys.exit(1 if problems else 0)
