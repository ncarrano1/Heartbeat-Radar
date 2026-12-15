"""Concept housing for the board, modelled round it and rendered by KiCad.

Run from the repository root:  python scripts/kicad/housing_render.py
Writes docs/images/50_housing_exploded.png and 51_housing_assembled.png. Nothing in
hardware/ is changed: the housing is hung on a temporary copy of the board as 3D models.

A concept, not a finished mechanical design: no fasteners, snaps or draft are modelled,
and it has not been printed or simulated with the antennas. What is worked out:
  - the cover over the antennas is half a wavelength thick in the plastic, so the
    reflections from its two faces cancel: 3.8 mm for Er 2.7 (assumed, ABS or PLA)
  - it stands half a wavelength in air, 6.2 mm, off the board, which also clears the
    tallest part, the 4.5 mm programming header
  - no metal in front of the antennas
"""
import math
import pathlib
import shutil
import subprocess
import sys
import tempfile
from sch_writer import HW, KICAD_CLI, PROJECT, REPO

C, F_GHZ, ER = 299.792458, 24.125, 2.7
GAP = round(C / F_GHZ / 2, 1)                       # board to cover: half a wavelength in air
COVER = round(C / F_GHZ / 2 / math.sqrt(ER), 1)     # cover: half a wavelength in the plastic
BW, BH, BT = 45.0, 57.5, 1.12                       # board
CLR, WALL, FLOOR, STAND = 0.5, 2.0, 2.0, 4.0        # clearance, side wall, floor, standoffs
R_IN = 4.0 + CLR
Z_FLOOR = -(BT + STAND)                             # top of the floor; z = 0 is the board's top face
USB_W, USB_Z = 13.4, (-2.0, 5.4)                    # opening for a USB-C plug's overmould
HOLES = [(x, y) for x in (4.0, BW - 4.0) for y in (4.0, BH - 4.0)]
N = 12                                              # segments in each corner

OUTER = (BW + 2 * (CLR + WALL), BH + 2 * (CLR + WALL), FLOOR - Z_FLOOR + GAP + COVER)


def outline(grow, r, usb=False):
    """Rounded rectangle round the board, board coordinates with y up. With usb, extra points at the opening."""
    x0, x1, y0, y1 = -grow, BW + grow, -BH - grow, grow
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        pts += [(cx + r * math.cos(math.radians(a0 + 90 * i / N)), cy + r * math.sin(math.radians(a0 + 90 * i / N)))
                for i in range(N + 1)]
        if usb and a0 == 180:
            pts += [(BW / 2 - USB_W / 2, y0), (BW / 2 + USB_W / 2, y0)]
    return pts


class Mesh:
    def __init__(self): self.v, self.f = [], []

    def face(self, *p):
        i = len(self.v); self.v += p; self.f.append(list(range(i, i + len(p))))

    def plate(self, pts, z0, z1):
        self.face(*[(x, y, z1) for x, y in pts]); self.face(*[(x, y, z0) for x, y in reversed(pts)])
        for a, b in zip(pts, pts[1:] + pts[:1]):
            self.face((*a, z0), (*b, z0), (*b, z1), (*a, z1))

    def wall(self, out, inn, spans):
        """Wall between two matching outlines; spans(i) gives the z ranges present at segment i."""
        n = len(out)
        for i in range(n):
            j = (i + 1) % n; a, b, c, d = out[i], out[j], inn[j], inn[i]
            for z0, z1 in spans(i):
                self.face((*a, z0), (*b, z0), (*b, z1), (*a, z1)); self.face((*c, z0), (*d, z0), (*d, z1), (*c, z1))
                self.face((*a, z1), (*b, z1), (*c, z1), (*d, z1)); self.face((*d, z0), (*c, z0), (*b, z0), (*a, z0))
                if spans((i - 1) % n) != spans(i): self.face((*d, z0), (*a, z0), (*a, z1), (*d, z1))
                if spans(j) != spans(i): self.face((*b, z0), (*c, z0), (*c, z1), (*b, z1))

    def disc(self, x, y, r, z0, z1):
        self.plate([(x + r * math.cos(2 * math.pi * k / 32), y + r * math.sin(2 * math.pi * k / 32)) for k in range(32)], z0, z1)

    def vrml(self, rgb, alpha=0.0):
        u = 1 / 2.54                                # KiCad reads VRML in units of 0.1 inch
        col = " ".join(map(str, rgb))
        return ("#VRML V2.0 utf8\nShape { appearance Appearance { material Material { diffuseColor %s "
                "specularColor 0.12 0.12 0.12 shininess 0.15 ambientIntensity 0.4 transparency %g } }\n"
                "geometry IndexedFaceSet { solid FALSE creaseAngle 0.5 coord Coordinate { point [ %s ] } coordIndex [ %s ] } }\n"
                % (col, alpha, ", ".join("%.5f %.5f %.5f" % tuple(c * u for c in p) for p in self.v),
                   " ".join(",".join(map(str, f)) + ",-1," for f in self.f)))


def base():
    m = Mesh()
    out, inn = outline(CLR + WALL, R_IN + WALL, True), outline(CLR, R_IN, True)
    cut = 3 * (N + 1)                               # the segment between the two opening points
    full, split = [(Z_FLOOR, GAP)], [(Z_FLOOR, USB_Z[0]), (USB_Z[1], GAP)]
    m.plate(outline(CLR + WALL, R_IN + WALL), Z_FLOOR - FLOOR, Z_FLOOR)
    m.wall(out, inn, lambda i: split if i == cut else full)
    for x, y in HOLES:
        m.disc(x, -y, 3.0, Z_FLOOR, -BT); m.disc(x, -y, 1.5, -BT, 0.6)      # post, and a peg through the hole
    return m


def cover():
    m = Mesh(); m.plate(outline(CLR + WALL, R_IN + WALL), GAP, GAP + COVER)
    return m


def render(out, lift, alpha, *args):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        shutil.copytree(HW / "lib", t / "lib"); shutil.copy(HW / f"{PROJECT}.kicad_pro", t)
        (t / "base.wrl").write_text(base().vrml((0.24, 0.28, 0.33)))
        (t / "cover.wrl").write_text(cover().vrml((0.74, 0.78, 0.82), alpha))
        s = (HW / f"{PROJECT}.kicad_pcb").read_text()
        i = s.index('(property "Reference" "H1"'); e = s.index("\n\t)\n", i) + 1       # end of mounting hole H1
        xyz = "(xyz %g %g %g)"
        add = "".join(f'\t\t(model "{t}/{n}.wrl" (offset {xyz % (-4, 4, z)}) (scale {xyz % (1, 1, 1)}) (rotate {xyz % (0, 0, 0)}))\n'
                      for n, z in (("base", 0), ("cover", lift)))
        pcb = t / f"{PROJECT}.kicad_pcb"; pcb.write_text(s[:e] + add + s[e:])
        subprocess.run([KICAD_CLI, "pcb", "render", "--perspective", "--quality", "high", "--background", "opaque",
                        *args, "-o", str(out), str(pcb)], check=True, capture_output=True)
    print("wrote", out)


if __name__ == "__main__":
    IMG = REPO / "docs" / "images"
    print("outside %.0f x %.1f x %.1f mm, cover %.1f mm, air gap %.1f mm" % (*OUTER, COVER, GAP))
    render(IMG / "50_housing_exploded.png", 30, 0.5, "--light-top", "0.1", "--light-camera", "0.45", "--light-side", "0.4",
           "--light-side-elevation", "35", "--rotate", "-62,0,32", "--zoom", "0.56", "-w", "1700", "-h", "1500")
    render(IMG / "51_housing_assembled.png", 0, 0.0, "--light-top", "0.3", "--light-camera", "0.25", "--light-side", "0.25", "--rotate", "-58,0,32", "--zoom", "0.68", "-w", "1700", "-h", "1300")
