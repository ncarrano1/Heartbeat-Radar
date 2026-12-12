"""Root sheet: one box per sub-sheet and the signals that run between them.

Run from the repository root:  python scripts/kicad/root_sheet.py
Rewrites hardware/heartbeat_radar.kicad_sch. The root holds no parts, only the
sheet boxes and the wires between them, so it is safe to regenerate.
"""
from sch_writer import Sheet

s = Sheet("root", comment="24 GHz CW vital-signs radar")
s.text("Heartbeat Radar", (10, 8), 3.0, bold=True)
s.text("Rails are global power symbols: +5V, +3V3_RF, +3V3_A, +3V3_D, GND.\n"
       "Only signals appear as sheet pins.", (10, 47))

power = s.subsheet("power", at=(10, 12), size=(16, 8),
                   pins=[("USB_D_P", "bidirectional", "right", 3),
                         ("USB_D_N", "bidirectional", "right", 4)])
radar = s.subsheet("radar", at=(10, 26), size=(16, 14),
                   pins=[("TX_ON", "input", "right", 3),
                         ("DIV_PWR_N", "input", "right", 4),
                         ("VTUNE_DAC", "input", "right", 5),
                         ("DIV_OUT", "output", "right", 6),
                         ("IFI", "output", "right", 11),
                         ("IFQ", "output", "right", 12)])
mcu = s.subsheet("mcu", at=(40, 12), size=(20, 22),
                 pins=[("USB_D_P", "bidirectional", "left", 3),
                       ("USB_D_N", "bidirectional", "left", 4),
                       ("TX_ON", "output", "left", 17),
                       ("DIV_PWR_N", "output", "left", 18),
                       ("VTUNE_DAC", "output", "left", 19),
                       ("DIV_OUT", "input", "left", 20),
                       ("ADC_CLK", "output", "right", 3),
                       ("ADC_SCLK", "output", "right", 4),
                       ("ADC_DIN", "output", "right", 5),
                       ("ADC_DOUT", "input", "right", 6),
                       ("ADC_CS_N", "output", "right", 7),
                       ("ADC_DRDY_N", "input", "right", 8),
                       ("ADC_SYNC_RST_N", "output", "right", 9),
                       ("REF_DAC", "output", "right", 11)])
baseband = s.subsheet("baseband", at=(74, 12), size=(22, 28),
                      pins=[("ADC_CLK", "input", "left", 3),
                            ("ADC_SCLK", "input", "left", 4),
                            ("ADC_DIN", "input", "left", 5),
                            ("ADC_DOUT", "output", "left", 6),
                            ("ADC_CS_N", "input", "left", 7),
                            ("ADC_DRDY_N", "output", "left", 8),
                            ("ADC_SYNC_RST_N", "input", "left", 9),
                            ("REF_DAC", "input", "left", 11),
                            ("IFI", "input", "left", 25),
                            ("IFQ", "input", "left", 26)])

# Every connection is a straight wire between two boxes.
for a, b, names in ((power, mcu, ["USB_D_P", "USB_D_N"]),
                    (radar, mcu, ["TX_ON", "DIV_PWR_N", "VTUNE_DAC", "DIV_OUT"]),
                    (mcu, baseband, ["ADC_CLK", "ADC_SCLK", "ADC_DIN", "ADC_DOUT", "ADC_CS_N",
                                     "ADC_DRDY_N", "ADC_SYNC_RST_N", "REF_DAC"]),
                    (radar, baseband, ["IFI", "IFQ"])):
    for name in names:
        assert a[name][1] == b[name][1], f"{name} is not on one row"
        s.wire(a[name], b[name])

s.write()
