"""Export the schematic sheets as PNG images for the README.

Run from the repository root:  python scripts/kicad/export_images.py
Uses KiCad's own PDF plot (kicad-cli) and pdftoppm, so the images are KiCad's
rendering of the files in hardware/. Writes docs/images/21_... to 25_....
"""
import pathlib
import subprocess
import tempfile
from sch_writer import HW, KICAD_CLI, PROJECT, REPO

NAMES = ["21_schematic_root", "22_schematic_power", "23_schematic_radar",
         "24_schematic_baseband", "25_schematic_mcu"]          # in sheet page order

with tempfile.TemporaryDirectory() as d:
    pdf = pathlib.Path(d) / "sch.pdf"
    subprocess.run([KICAD_CLI, "sch", "export", "pdf", "-o", str(pdf), str(HW / f"{PROJECT}.kicad_sch")],
                   check=True, capture_output=True)
    subprocess.run(["pdftoppm", "-r", "150", "-png", str(pdf), str(pathlib.Path(d) / "page")], check=True)
    pages = sorted(pathlib.Path(d).glob("page-*.png"))
    assert len(pages) == len(NAMES), f"expected {len(NAMES)} sheets, KiCad plotted {len(pages)}"
    for page, name in zip(pages, NAMES):
        out = REPO / "docs" / "images" / f"{name}.png"
        out.write_bytes(page.read_bytes())
        print("wrote", out.relative_to(REPO))

# ---- board ---------------------------------------------------------------------
# Plots of the board, cropped to its outline, and a 3D view.
import json
from board_tools_lite import BOARD_ORIGIN, BOARD_SIZE          # noqa: E402

PCB = HW / f"{PROJECT}.kicad_pcb"
PLOTS = [("26_board_top", "F.Cu,F.SilkS,Edge.Cuts"), ("27_board_assembly", "F.Fab,F.CrtYd,Edge.Cuts"),
         ("28_board_power_layer", "In2.Cu,Edge.Cuts"), ("29_board_bottom", "B.Cu,Edge.Cuts")]
DPI, MARGIN = 500, 1.0
with tempfile.TemporaryDirectory() as d:
    for name, layers in PLOTS:
        pdf = pathlib.Path(d) / "b.pdf"
        subprocess.run([KICAD_CLI, "pcb", "export", "pdf", "--ev", "--layers", layers, "--mode-single", "-o", str(pdf), str(PCB)],
                       check=True, capture_output=True)
        px = lambda mm: str(int(round(mm / 25.4 * DPI)))
        out = REPO / "docs" / "images" / name
        subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-singlefile",
                        "-x", px(BOARD_ORIGIN[0] - MARGIN), "-y", px(BOARD_ORIGIN[1] - MARGIN),
                        "-W", px(BOARD_SIZE[0] + 2 * MARGIN), "-H", px(BOARD_SIZE[1] + 2 * MARGIN), str(pdf), str(out)], check=True)
        print("wrote", out.relative_to(REPO).with_suffix(".png"))
out = REPO / "docs" / "images" / "30_board_3d.png"
subprocess.run([KICAD_CLI, "pcb", "render", "--side", "top", "--quality", "high", "--background", "opaque",
                "-w", "1500", "-h", "1900", "--zoom", "0.95", "-o", str(out), str(PCB)], check=True, capture_output=True)
print("wrote", out.relative_to(REPO))
out = REPO / "docs" / "images" / "49_board_3d_perspective.png"
subprocess.run([KICAD_CLI, "pcb", "render", "--perspective", "--quality", "high", "--background", "opaque", "--rotate", "-48,0,32",
                "-w", "1900", "-h", "1400", "--zoom", "0.72", "-o", str(out), str(PCB)], check=True, capture_output=True)
print("wrote", out.relative_to(REPO))
