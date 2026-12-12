"""First draft of the baseband sheet: two identical DC-coupled channels
(filter, buffer, filter), the ADS131M02 and the shared reference node.

Run from the repository root:  python scripts/kicad/baseband_sheet.py [--force]
Without --force an existing sheet is left alone and only checked.
Writes hardware/baseband.kicad_sch, checks the two TI symbols against the
datasheet pin tables typed in below, then checks the netlist KiCad exports.

Positions are in grid units of 2.54 mm. Where the values come from:
  ADS131M02 datasheet SBAS853A: TSSOP-20 pin table, 1 uF on AVDD and on DVDD,
    220 nF from CAP to DGND, unused digital inputs must not float, differential
    input impedance 330 kohm x 4.096 MHz / fMOD at gain 1, inputs between
    AGND - 1.3 V and AVDD, full scale +/-1.2 V.
  OPA2388 datasheet SBOS777D: SOIC-8 pin table, supply 2.5 to 5.5 V.
  CLAUDE.md: 1 kohm and 1 uF before and after the buffer, both AINxN inputs
    on one reference node, DC-coupled on purpose.
"""
import sys
import sch_writer as sw
from sch_writer import Sheet, check_nets, find

R0603, C0603 = "Resistor_SMD:R_0603_1608Metric", "Capacitor_SMD:C_0603_1608Metric"
RIGHT = dict(ref_at=(2.8, -1.27), val_at=(2.8, 1.27), justify="left")     # text beside a vertical part
ABOVE_BELOW = dict(ref_at=(0, -2.3), val_at=(0, 2.3))                     # text around a horizontal part
LIB = "heartbeat_radar"

# ---- datasheet pin tables, typed in by hand ----------------------------------
ADS131M02_TSSOP = {1: "AVDD", 2: "AGND", 3: "AIN0P", 4: "AIN0N", 5: "AIN1N", 6: "AIN1P",
                   7: "NC", 8: "NC", 9: "NC", 10: "NC", 11: "SYNC/RESET", 12: "CS", 13: "DRDY",
                   14: "SCLK", 15: "DOUT", 16: "DIN", 17: "CLKIN", 18: "CAP", 19: "DGND", 20: "DVDD"}
OPA2388_SOIC = {1: "OUT A", 2: "-IN A", 3: "+IN A", 4: "V-", 5: "+IN B", 6: "-IN B", 7: "OUT B", 8: "V+"}


def symbol_pins(name):
    """{pin number: (unit, name)} of a project-library symbol."""
    out = {}
    for sub in find(sw._library(LIB)[name], "symbol"):
        unit = int(str(sub[1]).rsplit("_", 2)[1])
        for p in find(sub, "pin"):
            out[int(str(find(p, "number")[0][1]))] = (unit, str(find(p, "name")[0][1]))
    return out


symbol_problems = []
got = symbol_pins("ADS131M02xPW")
for n, want in ADS131M02_TSSOP.items():
    have = got.get(n, (0, "missing"))[1].replace("~{", "").replace("}", "")
    if have != want: symbol_problems.append(f"ADS131M02 pin {n}: symbol says {have}, datasheet says {want}")
got = symbol_pins("OPA2388xD")
for n, want in OPA2388_SOIC.items():
    unit, name = got.get(n, (0, "missing"))
    if want.startswith("V"):
        have = name
    else:                                              # the symbol names op-amp pins +, - or nothing
        have = {"+": "+IN", "-": "-IN", "": "OUT"}.get(name, name) + " " + "AB"[unit - 1]
    if have != want: symbol_problems.append(f"OPA2388 pin {n}: symbol says {have}, datasheet says {want}")

s = Sheet("baseband", comment="I and Q filters and buffers, ADC, reference node")


def cap_to_gnd(ref, value, top):
    x, y = top
    s.sym("Device:C", ref, value, (x, y + 1.5), footprint=C0603, **RIGHT)
    s.power("GND", (x, y + 3))


def res_h(ref, value, left, footprint=R0603, **kw):
    """Horizontal resistor; returns its right-hand end."""
    x, y = left
    s.sym("Device:R_US", ref, value, (x + 1.5, y), rot=90, footprint=footprint, **ABOVE_BELOW, **kw)
    return (x + 3, y)


def testpoint(ref, at):
    s.sym("Connector:TestPoint", ref, "TestPoint", at, footprint="TestPoint:TestPoint_Pad_D1.0mm",
          ref_at=(0, -4.6), hide_value=True)


# ---- ADC ---------------------------------------------------------------------
A = s.sym(f"{LIB}:ADS131M02xPW", "U7", "ADS131M02IPW", (78, 34), fields={"MPN": "ADS131M02IPWR"})
assert A["3"] == (72, 29) and A["4"] == (72, 30) and A["6"] == (72, 32) and A["5"] == (72, 33)
assert A["1"] == (77, 27) and A["20"] == (79, 27) and A["18"] == (84, 39)


# ---- one channel: IF pin, RC, unity-gain buffer, RC, ADC input ---------------
def channel(r, unit, name, parts, adc_pin, adc_label):
    """r is the row of the incoming wire; the buffer output leaves on row r + 1."""
    rin, cin, rout, cout, tp_if, tp_adc = parts
    s.hlabel(name, (10, r), "input", rot=180)
    s.wire((10, r), (16, r))
    testpoint(tp_if, (13, r))
    end = res_h(rin, "1k", (16, r))
    cap_to_gnd(cin, "1uF", (22, r))
    U = s.sym(f"{LIB}:OPA2388xD", "U6", "OPA2388IDR", (30, r + 1), unit=unit,
              fields={"MPN": "OPA2388IDR"}, hide_value=True)     # the value is shown on the supply unit
    plus, minus, out = (U["3"], U["2"], U["1"]) if unit == 1 else (U["5"], U["6"], U["7"])
    assert plus == (27, r) and minus == (27, r + 2) and out == (33, r + 1)
    s.wire(end, plus)
    s.wire(minus, (26, r + 2), (26, r + 4), (34, r + 4), (34, r + 1))      # output back to -IN
    s.wire(out, (36, r + 1))
    end = res_h(rout, "1k", (36, r + 1))
    cap_to_gnd(cout, "1uF", (42, r + 1))
    testpoint(tp_adc, (46, r + 1))
    s.label(adc_label, (49, r + 1))
    s.wire(end, (67, r + 1), (67, adc_pin[1]), adc_pin)


channel(16, 1, "IFI", ("R11", "C14", "R12", "C15", "TP7", "TP8"), A["3"], "AIN0P")
channel(44, 2, "IFQ", ("R13", "C16", "R14", "C17", "TP9", "TP10"), A["6"], "AIN1P")

# Both negative inputs sit on the reference node.
for pin in (A["4"], A["5"]):
    s.wire(pin, (69, pin[1]))
    s.label("VREF", (69, pin[1]))

# Buffer supply.
P = s.sym(f"{LIB}:OPA2388xD", "U6", "OPA2388IDR", (18, 31), unit=3)
assert P["8"] == (17, 28) and P["4"] == (17, 34)
s.power("+3V3_A", (17, 26), lib=LIB)
s.wire((17, 26), P["8"])
s.wire((17, 27), (21, 27))
cap_to_gnd("C23", "100nF", (21, 27))
s.wire(P["4"], (17, 35))
s.power("GND", (17, 35))

# ---- reference node ----------------------------------------------------------
s.power("+3V3_A", (46, 27), lib=LIB)
s.sym("Device:R_US", "R15", "1k", (46, 28.5), footprint=R0603, **RIGHT)
s.sym("Device:R_US", "R16", "1k", (46, 31.5), footprint=R0603, **RIGHT)
s.power("GND", (46, 33))
s.wire((46, 30), (50, 30))
end = res_h("R17", "0R", (50, 30))
s.wire(end, (65, 30))
cap_to_gnd("C18", "10uF", (57, 30))
cap_to_gnd("C19", "100nF", (61, 30))
testpoint("TP11", (65, 30))
s.label("VREF", (53.5, 30))

# Optional: a DAC drives the reference instead of the divider. R19 not fitted.
s.hlabel("REF_DAC", (36, 36), "input", rot=180)
s.wire((36, 36), (38, 36))
end = res_h("R18", "1k", (38, 36))
s.wire(end, (43, 36))
end = res_h("R19", "0R", (43, 36), dnp=True,
            footprint="heartbeat_radar:R_0603_1608Metric_SharedPad")   # no courtyard: shares a pad with R17
s.wire(end, (55, 36), (55, 30))

# ---- ADC supplies, digital pins ----------------------------------------------
s.power("+3V3_A", (77, 22), lib=LIB)
s.wire((77, 22), A["1"])
s.wire((77, 24), (70, 24))
cap_to_gnd("C20", "1uF", (70, 24))
s.power("+3V3_D", (79, 20), lib=LIB)
s.wire((79, 20), A["20"])
s.wire((79, 24), (86, 24))
cap_to_gnd("C21", "1uF", (86, 24))
s.wire(A["18"], (88, 39))
cap_to_gnd("C22", "220nF", (88, 39))
s.wire(A["2"], (77, 42), (78, 42))
s.wire(A["19"], (78, 42), (78, 43))
s.power("GND", (78, 43))

for pin, name, shape in (("17", "ADC_CLK", "input"), ("14", "ADC_SCLK", "input"),
                         ("15", "ADC_DOUT", "output"), ("16", "ADC_DIN", "input"),
                         ("12", "ADC_CS_N", "input"), ("13", "ADC_DRDY_N", "output"),
                         ("11", "ADC_SYNC_RST_N", "input")):
    s.wire(A[pin], (90, A[pin][1]))
    s.hlabel(name, (90, A[pin][1]), shape)

# Pull-ups, joined to the two signals by name.
for row, ref, name in ((18, "R20", "ADC_CS_N"), (21, "R21", "ADC_SYNC_RST_N")):
    s.wire((92, row), (100, row))
    s.label(name, (92, row))
    end = res_h(ref, "10k", (100, row))
    s.wire(end, (105, row))
s.wire((105, 21), (105, 16))
s.power("+3V3_D", (105, 16), lib=LIB)

# ---- notes -------------------------------------------------------------------
s.text("Each channel: 1 kohm and 1 uF (160 Hz), unity-gain buffer, 1 kohm and 1 uF.\n"
       "DC-coupled on purpose. No AC coupling and no analog offset removal.", (10, 10))
s.text("I channel", (10, 13), 2.0, bold=True)
s.text("Q channel", (10, 41), 2.0, bold=True)
s.text("Reference node", (34, 25), 2.0, bold=True)
s.text("VREF = 1.65 V, set by R15 and R16. Change them once the DC level of\n"
       "the IF outputs has been measured.\n"
       "The ADC inputs are about 340 kohm each, so the divider is kept at 500 ohm:\n"
       "one channel then shifts the shared node by 0.15 % of its own signal.\n"
       "Option: move the 0 ohm link from R17 to R19 and a DAC sets VREF.\n"
       "Fit R17 or R19, never both. Their footprints share the VREF pad.", (24, 42.5))
s.text("ADC", (70, 17), 2.0, bold=True)
s.text("R20, R21: the ADC stays deselected and out of reset\n"
       "while the microcontroller pins float.", (88, 13))
s.text("Gain 1: full scale is +/-1.2 V around VREF. Inputs must stay between -1.3 V and AVDD.\n"
       "8 MHz clock and OSR 16384 give 244 samples per second.\n"
       "Pins 7 to 10 are not connected in the two-channel part.", (70, 50))

s.write(force="--force" in sys.argv)

# ---- what the sheet is supposed to connect -----------------------------------
EXPECTED = {
    "/Baseband/IFI": "TP7.1 R11.1",
    "Net-(U6A-+)": "R11.2 C14.1 U6.3",
    "Net-(U6A--)": "U6.2 U6.1 R12.1",
    "/Baseband/AIN0P": "R12.2 C15.1 TP8.1 U7.3",
    "/Baseband/IFQ": "TP9.1 R13.1",
    "Net-(U6B-+)": "R13.2 C16.1 U6.5",
    "Net-(U6B--)": "U6.6 U6.7 R14.1",
    "/Baseband/AIN1P": "R14.2 C17.1 TP10.1 U7.6",
    "/Baseband/VREF": "U7.4 U7.5 R17.2 C18.1 C19.1 TP11.1 R19.2",
    "Net-(R15-Pad2)": "R15.2 R16.1 R17.1",
    "/Baseband/REF_DAC": "R18.1",
    "Net-(R18-Pad2)": "R18.2 R19.1",
    "+3V3_A": "R15.1 U6.8 C23.1 U7.1 C20.1",
    "+3V3_D": "U7.20 C21.1 R20.2 R21.2",
    "GND": "C14.2 C15.2 C16.2 C17.2 R16.2 C18.2 C19.2 U6.4 C23.2 U7.2 U7.19 C20.2 C21.2 C22.2",
    "Net-(U7-CAP)": "U7.18 C22.1",
    "/Baseband/ADC_CLK": "U7.17",
    "/Baseband/ADC_SCLK": "U7.14",
    "/Baseband/ADC_DOUT": "U7.15",
    "/Baseband/ADC_DIN": "U7.16",
    "/Baseband/ADC_CS_N": "U7.12 R20.1",
    "/Baseband/ADC_DRDY_N": "U7.13",
    "/Baseband/ADC_SYNC_RST_N": "U7.11 R21.1",
}
problems = symbol_problems + check_nets(EXPECTED)
print("\n".join("PROBLEM: " + p for p in problems) if problems else
      f"Symbol check: ADS131M02 and OPA2388 pins match the datasheet tables.\n"
      f"Netlist check: all {len(EXPECTED)} nets on the baseband sheet connect exactly the pins intended.")
sys.exit(1 if problems else 0)
