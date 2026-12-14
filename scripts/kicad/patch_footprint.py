"""Write the patch antenna footprint, Antenna_Patch_24GHz_Inset, from rf_design.DESIGN.

Run from the repository root with any Python:  python3 scripts/kicad/patch_footprint.py
board.py --force calls write() too, so the footprint always matches the numbers the
board is drawn from. The footprint keeps its name, so the schematic does not change.
The rev 0.1 version, for RO4350B, is in git history.

The footprint is one custom pad: the patch with its inset notch and the feed strip
inside it, on F.Cu and F.Mask, so the solder mask is opened over the patch. The
origin is the patch centre and the feed enters from +Y. The pad's anchor is a small
square at the patch edge, inside the feed strip, where the track joins.
"""
import pathlib
import subprocess
import uuid

from rf_design import DESIGN, FR4

KICAD_CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
LIB = pathlib.Path(__file__).resolve().parents[2] / "hardware" / "lib" / "heartbeat_radar.pretty"
NAME = "Antenna_Patch_24GHz_Inset"


def _u():
    return str(uuid.uuid4())


def text(p=None):
    p = p or DESIGN["patch"]
    W, L, d, g, f = p["W"], p["L"], p["inset"], p["gap"], p["feed"]
    a = round(f - 0.04, 2)                       # anchor square, narrower than the feed strip
    ay = round(L / 2 - a / 2, 4)                 # anchor centre, touching the patch edge
    top, bot, ins = -L / 2 - ay, L / 2 - ay, L / 2 - d - ay
    fh, gh, wh = f / 2, f / 2 + g, W / 2
    pts = [(-wh, top), (wh, top), (wh, bot), (gh, bot), (gh, ins), (fh, ins), (fh, bot),
           (-fh, bot), (-fh, ins), (-gh, ins), (-gh, bot), (-wh, bot)]
    xy = " ".join(f"(xy {x:.4f} {y:.4f})" for x, y in pts)
    descr = (f"24 GHz inset-fed patch on {FR4['h']} mm FR-4 (7628 prepreg, JLCPCB stack JLC04121H-7628, "
             f"Er {FR4['er']} assumed at 24 GHz): {W} x {L} mm, inset {d} mm deep, {g} mm gaps, {f} mm feed. "
             f"Origin at the patch centre, feed enters from +Y. Solder mask opened over the patch. "
             f"First-cut dimensions from scripts/kicad/rf_design.py, not yet checked in Momentum.")
    return f"""(footprint "{NAME}"
	(version 20260206)
	(generator "pcbnew")
	(generator_version "10.0")
	(layer "F.Cu")
	(descr "{descr}")
	(tags "antenna patch 24GHz")
	(property "Reference" "REF**" (at 0 {-(L / 2 + 1.0):.3f} 0) (layer "F.Fab") (uuid "{_u()}")
		(effects (font (size 0.8 0.8) (thickness 0.12))))
	(property "Value" "{NAME}" (at 0 {L / 2 + 1.6:.3f} 0) (layer "F.Fab") (uuid "{_u()}")
		(effects (font (size 0.5 0.5) (thickness 0.08))))
	(property "Datasheet" "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "{_u()}")
		(effects (font (size 1.27 1.27))))
	(property "Description" "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "{_u()}")
		(effects (font (size 1.27 1.27))))
	(attr smd exclude_from_pos_files exclude_from_bom)
	(duplicate_pad_numbers_are_jumpers no)
	(fp_rect (start {-(wh + 1.0):.3f} {-(L / 2 + 1.0):.3f}) (end {wh + 1.0:.3f} {L / 2 + 1.0:.3f})
		(stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "{_u()}"))
	(pad "1" smd custom (at 0 {ay}) (size {a} {a}) (layers "F.Cu" "F.Mask")
		(options (clearance outline) (anchor rect))
		(primitives (gr_poly (pts {xy}) (width 0) (fill yes)))
		(uuid "{_u()}"))
	(embedded_fonts no)
)
"""


def write():
    path = LIB / f"{NAME}.kicad_mod"
    path.write_text(text())
    r = subprocess.run([KICAD_CLI, "fp", "upgrade", "--force", str(LIB)], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("kicad-cli could not load the footprint library:\n" + r.stdout + r.stderr)
    return path


if __name__ == "__main__":
    print("wrote", write())
