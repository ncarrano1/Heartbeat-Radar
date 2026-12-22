"""Export the manufacturing files for the board into hardware/fab/.

Run from the repository root:  python scripts/kicad/export_fab.py

Writes Gerbers for the four copper layers, the masks, paste, silkscreen and the
outline; Excellon drill files (plated and unplated separately) with a drill map;
a component position file and a bill of materials for assembly, plus the same two in
JLCPCB's formats with LCSC part numbers; and a zip of the board files for sending to a fab.
The files are KiCad's own output (kicad-cli) from hardware/heartbeat_radar.kicad_pcb.
Run it again after any change to the board: the folder is emptied first.
"""
import pathlib
import re
import shutil
import subprocess
import zipfile
from sch_writer import HW, KICAD_CLI, PROJECT, REPO

PCB = HW / f"{PROJECT}.kicad_pcb"
OUT = HW / "fab"
LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.SilkS,Edge.Cuts"


def run(*args):
    r = subprocess.run([KICAD_CLI, *args], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"kicad-cli {' '.join(args[:3])} failed:\n{r.stdout}{r.stderr}")


if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
run("pcb", "export", "gerbers", "--layers", LAYERS, "--subtract-soldermask", "--check-zones", "-o", str(OUT) + "/", str(PCB))
run("pcb", "export", "drill", "--format", "excellon", "--excellon-units", "mm", "--excellon-separate-th",
    "--generate-map", "--map-format", "pdf", "-o", str(OUT) + "/", str(PCB))
run("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "front", "--exclude-dnp",
    "-o", str(OUT / f"{PROJECT}-top-pos.csv"), str(PCB))
# The antennas and test points are copper only: nothing is placed there, so they are taken out
# of the position file. Parts marked "do not populate" (R5, R19) are already left out by KiCad.
pos = OUT / f"{PROJECT}-top-pos.csv"
rows = pos.read_text().splitlines()
kept = [rows[0]] + [r for r in rows[1:] if not r.strip('"').startswith(("AE", "TP"))]
pos.write_text("\n".join(kept) + "\n")
print(f"position file: {len(kept) - 1} parts to place, {len(rows) - len(kept)} copper-only footprints left out")

# ---- bill of materials, for a turnkey assembly quote ---------------------------------
# KiCad lists the parts from the schematic. This adds what an assembler needs to buy them:
# a maker and part number where one is chosen, and a specification where any equivalent will do.
# "Suggested" marks a part nobody has confirmed yet.
import csv, io, tempfile                                          # noqa: E402
SPEC = {   # (value, package) -> (manufacturer, part number, specification or note)
    ("100nF", "C_0603_1608Metric"): ("", "", "Ceramic, X7R, 16 V or higher, 10 %"),
    ("2.2uF", "C_0603_1608Metric"): ("", "", "Ceramic, X7R, 16 V or higher, 10 %. Regulator capacitor: no lower voltage rating"),
    ("1uF", "C_0402_1005Metric"): ("", "", "Ceramic, X5R or X7R, 10 V or higher, 10 %"),
    ("1uF", "C_0603_1608Metric"): ("", "", "Ceramic, X7R, 16 V or higher, 10 %. Must be X7R"),
    ("10uF", "C_0603_1608Metric"): ("", "", "Ceramic, X5R or X7R, 10 V or higher, 20 %"),
    ("220nF", "C_0603_1608Metric"): ("", "", "Ceramic, X7R, 16 V or higher, 10 %"),
    ("4.7uF", "C_0603_1608Metric"): ("", "", "Ceramic, X5R or X7R, 10 V or higher, 20 %"),
    ("10pF", "C_0603_1608Metric"): ("", "", "Ceramic, C0G (NP0), 50 V, 5 %"),
    ("USB_C_Receptacle_USB2.0_16P", "USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal"):
        ("GCT", "USB4105-GF-A-060", "USB-C receptacle, USB 2.0, 16 pin, top mount, 0.60 mm shell stakes. USB4105-GF-A also fits"),
    ("SWD", "PinHeader_2x05_P1.27mm_Vertical_SMD"):
        ("Samtec", "FTSH-105-01-L-DV", "Header, 2x5, 1.27 mm pitch, vertical, surface mount. Suggested part, footprint not yet confirmed"),
    ("BSS209PW", "SOT-323_SC-70"): ("Infineon", "BSS209PW", "P-channel MOSFET, SOT-323. Orderable code believed to be BSS209PWH6327XTSA1"),
    ("USBLC6-2SC6", "SOT-23-6"): ("STMicroelectronics", "USBLC6-2SC6", ""),
    ("LP5907MFX-3.3", "SOT-23-5"): ("Texas Instruments", "LP5907MFX-3.3/NOPB", ""),
    ("BGT24LTR11N16", "Infineon_TSNP-16-9_2.4x2.4mm_P0.5mm_EP1.5x1.5mm"):
        ("Infineon", "BGT24LTR11N16", "No substitute. Orderable code believed to be BGT24LTR11N16E6327XTSA1"),
    ("OPA2388IDR", "SOIC-8_3.9x4.9mm_P1.27mm"): ("Texas Instruments", "OPA2388IDR", ""),
    ("ADS131M02IPW", "TSSOP-20_4.4x6.5mm_P0.65mm"): ("Texas Instruments", "ADS131M02IPWR", ""),
    ("STM32L432KCU6", "QFN-32-1EP_5x5mm_P0.5mm_EP3.45x3.45mm"): ("STMicroelectronics", "STM32L432KCU6", ""),
    ("32.768kHz", "Crystal_SMD_3215-2Pin_3.2x1.5mm"):
        ("Abracon", "ABS07-32.768KHZ-7-T", "Crystal, 32.768 kHz, 3.2 x 1.5 mm, 7 pF load, 20 ppm. Suggested part"),
}
with tempfile.TemporaryDirectory() as d:
    raw = pathlib.Path(d) / "bom.csv"
    run("sch", "export", "bom", "--fields", "Reference,Value,Footprint,${QUANTITY},${DNP}",
        "--group-by", "Value,Footprint,${DNP}", "--ref-range-delimiter", "", "-o", str(raw), str(HW / f"{PROJECT}.kicad_sch"))
    parts = list(csv.DictReader(io.StringIO(raw.read_text())))
bom = OUT / f"{PROJECT}-bom.csv"
missing = []
with bom.open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Item", "Qty", "Reference", "Value", "Package", "Manufacturer", "Part number", "Specification", "Fit"])
    n = 0
    for r in parts:
        if r["Reference"].startswith(("AE", "TP")):            # copper only, nothing to buy
            continue
        package = r["Footprint"].split(":")[-1]
        fit = "Do not fit" if r["DNP"] else "Fit"
        if package.startswith("R_"):
            maker, mpn, spec = "", "", ("0 ohm jumper" if r["Value"] == "0R" else "Thick film, 1 %")
            package = package.replace("_SharedPad", "")
        elif (r["Value"], package) in SPEC:
            maker, mpn, spec = SPEC[(r["Value"], package)]
        else:
            maker = mpn = spec = ""; missing.append(r["Reference"])
        n += 1
        w.writerow([n, r["QUANTITY"], r["Reference"], r["Value"], package, maker, mpn, spec, fit])
print(f"bill of materials: {n} lines" + (f"; NO SPECIFICATION for {missing}" if missing else ""))

# ---- JLCPCB assembly files ---------------------------------------------------------
# JLCPCB's assembly service takes its own two formats: a bill of materials with an LCSC part
# number on each line, and a placement file ("CPL"). The numbers are the ones priced in
# docs/fab_inquiry.md; the basic-part ones were checked against JLCPCB's part list on 2026-12-14.
# Parts not fitted (R5, R19) are left out of both files.
LCSC = {   # (value, package) -> LCSC part number
    ("100nF", "C_0603_1608Metric"): "C14663",       # YAGEO, 50 V X7R, basic
    ("2.2uF", "C_0603_1608Metric"): "C337443",      # Taiyo Yuden EMK107BB7225KA-T, 16 V X7R
    ("1uF", "C_0402_1005Metric"): "C52923",         # Samsung, 25 V X5R, basic
    ("1uF", "C_0603_1608Metric"): "C106248",        # YAGEO CC0603KRX7R7BB105, 16 V X7R
    ("10uF", "C_0603_1608Metric"): "C19702",        # Samsung, 10 V X5R, basic
    ("220nF", "C_0603_1608Metric"): "C21120",       # Samsung, 25 V X7R, basic
    ("4.7uF", "C_0603_1608Metric"): "C19666",       # Samsung, 16 V X5R, basic
    ("10pF", "C_0603_1608Metric"): "C1634",         # Samsung, 50 V C0G, basic
    ("USB_C_Receptacle_USB2.0_16P", "USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal"): "C3025063",   # USB4105-GF-A-060; C3020560 (0.95 mm stakes) also fits
    ("SWD", "PinHeader_2x05_P1.27mm_Vertical_SMD"): "C150517",   # Amphenol 20021121-00010C4LF
    ("BSS209PW", "SOT-323_SC-70"): "C151491",
    ("5.1k", "R_0603_1608Metric"): "C23186", ("16k", "R_0402_1005Metric"): "C25759",
    ("0R", "R_0603_1608Metric"): "C21189", ("10k", "R_0603_1608Metric"): "C25804",
    ("100k", "R_0603_1608Metric"): "C25803", ("1k", "R_0603_1608Metric"): "C21190",
    ("100R", "R_0603_1608Metric"): "C22775", ("10R", "R_0603_1608Metric"): "C22859",
    ("33R", "R_0603_1608Metric"): "C23140", ("1R", "R_0603_1608Metric"): "C22936",
    ("USBLC6-2SC6", "SOT-23-6"): "C2827654",        # TECH PUBLIC's version of the ST part
    ("LP5907MFX-3.3", "SOT-23-5"): "C80670",
    ("BGT24LTR11N16", "Infineon_TSNP-16-9_2.4x2.4mm_P0.5mm_EP1.5x1.5mm"): "C534254",   # same chip as C2151599, which is not stocked
    ("OPA2388IDR", "SOIC-8_3.9x4.9mm_P1.27mm"): "C1517414",
    ("ADS131M02IPW", "TSSOP-20_4.4x6.5mm_P0.65mm"): "C2922448",
    ("STM32L432KCU6", "QFN-32-1EP_5x5mm_P0.5mm_EP3.45x3.45mm"): "C1337280",
    ("32.768kHz", "Crystal_SMD_3215-2Pin_3.2x1.5mm"): "C19723462",
}
jbom = OUT / f"{PROJECT}-jlcpcb-bom.csv"
no_lcsc, fitted = [], set()
with jbom.open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for r in parts:
        if r["Reference"].startswith(("AE", "TP")) or r["DNP"]:
            continue
        package = r["Footprint"].split(":")[-1].replace("_SharedPad", "")
        value = r["Value"].replace("/NOPB", "")
        num = LCSC.get((value, package), "")
        if not num:
            no_lcsc.append(r["Reference"])
        fitted.update(r["Reference"].split(","))
        w.writerow([r["Value"], r["Reference"], package, num])
# JLCPCB's own part drawings start from a different angle than KiCad's for these packages, and its
# USB connector has a different origin. Found by comparing pin 1 in JLCPCB's placement preview with
# the board, 2026-12-22, for the LCSC parts above. Degrees are added, millimetres are moved up.
JLC_TURN = {"U1": 270, "U2": 180, "U3": 180, "U4": 180, "U5": 180, "U6": 270, "U7": 270, "Q1": 180, "J2": 90}
JLC_UP = {"J1": 1.5}
jcpl = OUT / f"{PROJECT}-jlcpcb-cpl.csv"
placed = set()
with jcpl.open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for row in csv.DictReader(io.StringIO(pos.read_text())):
        placed.add(row["Ref"])
        turn = (float(row["Rot"]) + JLC_TURN.get(row["Ref"], 0)) % 360
        w.writerow([row["Ref"], f"{float(row['PosX']):.4f}mm", f"{float(row['PosY']) + JLC_UP.get(row['Ref'], 0):.4f}mm",
                    "Top" if row["Side"] == "top" else "Bottom", f"{turn:g}"])
print(f"JLCPCB files: {len(fitted)} parts in the bill of materials, {len(placed)} in the placement file"
      + (f"; NO LCSC NUMBER for {no_lcsc}" if no_lcsc else "")
      + (f"; MISMATCH between them: {sorted(fitted ^ placed)}" if fitted != placed else ""))

# ---- summary: what was written, and the holes by size ----------------------------
files = sorted(p for p in OUT.iterdir() if p.is_file())
for p in files:
    print(f"  {p.relative_to(REPO)}  {p.stat().st_size:,} bytes")
for drl in sorted(OUT.glob("*.drl")):
    text = drl.read_text()
    tools = dict(re.findall(r"^(T\d+)C([\d.]+)", text, re.M))
    counts, cur = {}, None
    for line in text.split("%", 1)[-1].splitlines():           # body, after the header
        if re.fullmatch(r"T\d+", line):
            cur = line
        elif cur and line.startswith("X"):
            counts[cur] = counts.get(cur, 0) + (0 if "G85" not in line and line.count("X") > 1 else 1)
    kind = "unplated" if "NPTH" in drl.name else "plated"
    print(f"{kind} holes: " + ", ".join(f"{counts.get(t, 0)} x {float(d):g} mm" for t, d in tools.items()))

zpath = OUT / f"{PROJECT}_fab.zip"
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    for p in files:                                            # the board files only: the bill of
        if p.suffix != ".csv":                                 # materials and position file are
            z.write(p, p.name)                                 # uploaded separately for assembly
print("wrote", zpath.relative_to(REPO))
