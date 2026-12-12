"""First draft of the microcontroller sheet: STM32L432KC, supplies, 32.768 kHz
crystal, USB and the SWD header. The pins are assigned here.

Run from the repository root:  python scripts/kicad/mcu_sheet.py [--force]
Without --force an existing sheet is left alone and only checked.
Writes hardware/mcu.kicad_sch, checks the pin assignment against the
alternate functions KiCad's STM32L432KC symbol lists for each pin, then checks
the netlist KiCad exports.

Positions are in grid units of 2.54 mm. Where the values come from:
  STM32L432KC datasheet DS11451 Rev 4: Table 14 (pins), Tables 15 and 16
    (alternate functions), Figure 9 (n x 100 nF + 4.7 uF on VDD, 10 nF + 1 uF
    on VDDA), Figure 20 (0.1 uF on NRST), Figure 14 (crystal, two load
    capacitors, no resistor). VDDA is independent of VDD. USB has its own
    pull-up on DP and needs no crystal.
  ADS131M02 datasheet: a source-termination resistor at the clock source.
  CLAUDE.md: the SWD header pinout, which must not be changed.
"""
import sys
import sch_writer as sw
from sch_writer import Sheet, check_nets, find

R0603, C0603 = "Resistor_SMD:R_0603_1608Metric", "Capacitor_SMD:C_0603_1608Metric"
RIGHT = dict(ref_at=(2.8, -1.27), val_at=(2.8, 1.27), justify="left")     # text beside a vertical part
ABOVE_BELOW = dict(ref_at=(0, -2.3), val_at=(0, 2.3))                     # text around a horizontal part
LIB = "heartbeat_radar"
MCU = "MCU_ST_STM32L4:STM32L432KCUx"

# ---- pin assignment ----------------------------------------------------------
# pin number: (port, signal, function the pin must offer, or None for plain GPIO)
ASSIGN = {
    6: ("PA0", "DIV_OUT", "TIM2_CH1"),            # also TIM2_ETR: count or capture the divider
    7: ("PA1", "ADC_SCLK", "SPI1_SCK"),
    8: ("PA2", "ADC_SYNC_RST_N", None),
    9: ("PA3", "TX_ON", None),                    # next to the DAC pins: the short way to the transceiver
    10: ("PA4", "VTUNE_DAC", "DAC1_OUT1"),
    11: ("PA5", "REF_DAC", "DAC1_OUT2"),
    12: ("PA6", "ADC_DOUT", "SPI1_MISO"),
    13: ("PA7", "ADC_DIN", "SPI1_MOSI"),
    14: ("PB0", "ADC_CS_N", "SPI1_NSS"),
    15: ("PB1", "ADC_DRDY_N", None),              # external interrupt line 1
    18: ("PA8", "ADC_CLK", "RCC_MCO"),            # also TIM1_CH1
    29: ("PB6", "DIV_PWR_N", None),               # on the side of the chip that faces the divider switch
    21: ("PA11", "USB_D_N", "USB_DM"),
    22: ("PA12", "USB_D_P", "USB_DP"),
    23: ("PA13", "SWDIO", "SYS_JTMS-SWDIO"),
    24: ("PA14", "SWCLK", "SYS_JTCK-SWCLK"),
    2: ("PC14", "OSC32_IN", "RCC_OSC32_IN"),
    3: ("PC15", "OSC32_OUT", "RCC_OSC32_OUT"),
}
UNUSED = {19: "PA9", 20: "PA10", 25: "PA15", 26: "PB3", 27: "PB4", 28: "PB5", 30: "PB7"}

lsym = sw.lib_symbol(MCU)
offered = {}
for sub in find(lsym, "symbol"):
    for p in find(sub, "pin"):
        offered[int(str(find(p, "number")[0][1]))] = (str(find(p, "name")[0][1]),
                                                      {str(a[1]) for a in find(p, "alternate")})
assign_problems = []
for n, (port, signal, need) in ASSIGN.items():
    name, alts = offered[n]
    if name != port: assign_problems.append(f"pin {n} is {name}, not {port}")
    if need and need not in alts: assign_problems.append(f"pin {n} ({port}) does not offer {need} for {signal}")
for n, port in UNUSED.items():
    if offered[n][0] != port: assign_problems.append(f"pin {n} is {offered[n][0]}, not {port}")

s = Sheet("mcu", comment="STM32L432KC, crystal, USB, SWD header")


def cap_to_gnd(ref, value, top):
    x, y = top
    s.sym("Device:C", ref, value, (x, y + 1.5), footprint=C0603, **RIGHT)
    s.power("GND", (x, y + 3))


def res_h(ref, value, left, **kw):
    x, y = left
    s.sym("Device:R_US", ref, value, (x + 1.5, y), rot=90, footprint=R0603, **ABOVE_BELOW, **kw)
    return (x + 3, y)


# ---- microcontroller ---------------------------------------------------------
U = s.sym(MCU, "U8", "STM32L432KCU6", (58, 36), fields={"MPN": "STM32L432KCU6"})
assert U["6"] == (63, 28) and U["25"] == (63, 43) and U["4"] == (53, 28) and U["30"] == (53, 41)
assert U["1"] == (57, 25) and U["17"] == (58, 25) and U["5"] == (59, 25) and U["16"] == (58, 46)

SHAPE = {"DIV_OUT": "input", "ADC_DOUT": "input", "ADC_DRDY_N": "input",
         "USB_D_N": "bidirectional", "USB_D_P": "bidirectional"}
for n, (port, signal, need) in ASSIGN.items():
    x, y = U[str(n)]
    shape = SHAPE.get(signal, "output")
    if signal in ("SWDIO", "SWCLK"):
        s.wire((x, y), (x + 1, y)); s.label(signal, (x + 1, y))
    elif signal == "ADC_CLK":                      # source termination at the clock source
        s.wire((x, y), (74, y))
        end = res_h("R24", "33R", (74, y))
        s.wire(end, (79, y)); s.hlabel(signal, (79, y), shape)
    elif signal.startswith("OSC32"):
        pass                                       # drawn with the crystal below
    elif x > 58:
        s.wire((x, y), (66, y)); s.hlabel(signal, (66, y), shape)
    else:
        s.wire((x, y), (49, y)); s.hlabel(signal, (49, y), shape, rot=180)
for n in UNUSED:
    s.nc(U[str(n)])

# Supplies. Both VDD pins on the digital rail, with ST's decoupling.
s.wire(U["1"], (57, 23), (58, 23))
s.wire(U["17"], (58, 14))
s.power("+3V3_D", (58, 14), lib=LIB)
s.wire((58, 16), (43, 16))
cap_to_gnd("C25", "100nF", (53, 16))
cap_to_gnd("C26", "100nF", (48, 16))
cap_to_gnd("C24", "4.7uF", (43, 16))

# VDDA is also the DAC reference in this package, so it comes from the analog rail.
s.wire(U["5"], (59, 20), (72, 20))
s.power("PWR_FLAG", (61, 20))
cap_to_gnd("C27", "1uF", (64, 20))
cap_to_gnd("C28", "100nF", (68, 20))
end = res_h("R22", "10R", (72, 20))
s.wire(end, (77, 20), (77, 18))
s.power("+3V3_A", (77, 18), lib=LIB)
s.label("VDDA", (69.5, 20))

s.wire(U["16"], (58, 47))
s.power("GND", (58, 47))

# Reset: ST's 100 nF. The pin has its own pull-up.
s.wire(U["4"], (51, 28), (51, 22), (40, 22))
cap_to_gnd("C29", "100nF", (40, 22))
s.label("NRST", (43, 22))

# BOOT0 low: start from flash.
s.wire(U["31"], (49, 30), (49, 26), (47, 26))
s.sym("Device:R_US", "R23", "10k", (45.5, 26), rot=90, footprint=R0603, **ABOVE_BELOW)
s.wire((44, 26), (42, 26), (42, 27))
s.power("GND", (42, 27))

# 32.768 kHz crystal on the low-speed oscillator.
s.wire(U["2"], (50, 32), (50, 31), (32, 31))
s.wire(U["3"], (51, 33), (51, 34), (36, 34))
s.sym("Device:Crystal", "Y1", "32.768kHz", (44, 32.5), rot=90,
      footprint="Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm", ref_at=(-7.0, -1.27), val_at=(-11.0, 1.27))
cap_to_gnd("C30", "10pF", (32, 31))
cap_to_gnd("C31", "10pF", (36, 34))

# ---- SWD header --------------------------------------------------------------
J = s.sym("Connector_Generic:Conn_02x05_Odd_Even", "J2", "SWD", (20, 46),
          footprint="Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical_SMD")
assert J["1"] == (18, 44) and J["2"] == (23, 44) and J["9"] == (18, 48) and J["10"] == (23, 48)
s.wire(J["1"], (13, 44)); s.label("NRST", (13, 44))
s.wire(J["2"], (24, 44)); s.label("SWCLK", (24, 44))
s.wire(J["4"], (24, 45)); s.label("SWDIO", (24, 45))
s.nc(J["3"]); s.nc(J["9"]); s.nc(J["10"])
s.wire(J["5"], (15, 46), (15, 47)); s.power("GND", (15, 47))
s.wire(J["6"], (30, 46), (30, 47)); s.power("GND", (30, 47))
s.wire(J["7"], (17, 47), (17, 50), (32, 50))        # pins 7 and 8 joined under the header
s.wire(J["8"], (27, 47), (27, 50))
end = res_h("R25", "0R", (32, 50))
s.wire(end, (37, 50), (37, 49))
s.power("+3V3_D", (37, 49), lib=LIB)

# ---- notes -------------------------------------------------------------------
s.text("Microcontroller", (40, 9), 2.0, bold=True)
s.text("USB needs no crystal and no external resistors:\n"
       "the DP pull-up is inside the chip.\n"
       "DIV_OUT on PA0 can be counted (TIM2_ETR) or\n"
       "captured (TIM2_CH1).\n"
       "ADC_CLK is MCO on PA8: 8 MHz. R24 is the source\n"
       "termination TI asks for.\n"
       "SPI1 is on PA1, PA6, PA7 because PA4 and PA5\n"
       "are the two DAC outputs.\n"
       "Free pins: PA9, PA10, PA15, PB3, PB4, PB5, PB7.", (84, 35))
s.text("VDDA is the DAC reference in this package.\n"
       "It is fed from the analog rail through R22,\n"
       "so the tuning and reference DACs do not\n"
       "carry digital-rail noise.", (84, 23))
s.text("Y1: 32.768 kHz, 3.2 x 1.5 mm.\n"
       "C30 and C31 are 10 pF for a crystal with a 7 pF load.\n"
       "Recalculate for the crystal that is bought.", (8, 39))
s.text("SWD header, 2x5, 1.27 mm", (10, 42), 2.0, bold=True)
s.text("1 NRST, 2 SWCLK, 4 SWDIO, 5 and 6 GND, 7 and 8 3.3 V.\n"
       "This pinout matches the existing programming cable. Do not change it.\n"
       "Remove R25 if the programmer drives 3.3 V on pins 7 and 8.", (10, 56))

s.write(force="--force" in sys.argv)

# ---- what the sheet is supposed to connect -----------------------------------
EXPECTED = {
    "+3V3_D": "U8.1 U8.17 C24.1 C25.1 C26.1 R25.2",
    "/Microcontroller/VDDA": "U8.5 C27.1 C28.1 R22.1",
    "+3V3_A": "R22.2",
    "GND": "U8.16 U8.32 U8.33 C24.2 C25.2 C26.2 C27.2 C28.2 C29.2 C30.2 C31.2 R23.1 J2.5 J2.6",
    "/Microcontroller/NRST": "U8.4 C29.1 J2.1",
    "/Microcontroller/SWCLK": "U8.24 J2.2",
    "/Microcontroller/SWDIO": "U8.23 J2.4",
    "Net-(U8-PH3)": "U8.31 R23.2",
    "Net-(U8-PC14)": "U8.2 Y1.2 C30.1",       # the crystal is symmetric
    "Net-(U8-PC15)": "U8.3 Y1.1 C31.1",
    "Net-(J2-Pin_7)": "J2.7 J2.8 R25.1",
    "Net-(U8-PA8)": "U8.18 R24.1",
    "/ADC_CLK": "R24.2",
    "/DIV_OUT": "U8.6", "/ADC_SCLK": "U8.7", "/ADC_SYNC_RST_N": "U8.8", "/VTUNE_DAC": "U8.10",
    "/REF_DAC": "U8.11", "/ADC_DOUT": "U8.12", "/ADC_DIN": "U8.13", "/ADC_CS_N": "U8.14",
    "/ADC_DRDY_N": "U8.15", "/TX_ON": "U8.9", "/DIV_PWR_N": "U8.29",
    "/USB_D_N": "U8.21", "/USB_D_P": "U8.22",
}
problems = assign_problems + check_nets(EXPECTED)
print("\n".join("PROBLEM: " + p for p in problems) if problems else
      f"Pin assignment: all {len(ASSIGN)} assigned pins offer the function they are used for.\n"
      f"Netlist check: all {len(EXPECTED)} nets on the microcontroller sheet connect exactly the pins intended.")
sys.exit(1 if problems else 0)
