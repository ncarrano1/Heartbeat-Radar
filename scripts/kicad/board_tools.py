"""Drafting aid for the board: place footprints, draw copper and run checks
through KiCad's own Python module (pcbnew).

Run the board script with the Python that ships inside KiCad, because that is
where pcbnew lives:

  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 scripts/kicad/board.py

All coordinates in the calls are millimetres from the board's top-left corner,
x to the right and y down.
"""
import json
import pathlib
import re
import subprocess
import tempfile

import pcbnew
import sch_writer as sw
from sch_writer import parse, find

HW, REPO, PROJECT = sw.HW, sw.REPO, sw.PROJECT
PCB = HW / f"{PROJECT}.kicad_pcb"
PRO = HW / f"{PROJECT}.kicad_pro"
KICAD_FOOTPRINTS = pathlib.Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints")
from board_tools_lite import BOARD_ORIGIN as ORIGIN     # where the board's top-left corner sits on the sheet

F_CU, IN1, IN2, B_CU = pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu
LAYER = {"F": F_CU, "GND": IN1, "PWR": IN2, "B": B_CU}


def mm(v):
    return pcbnew.FromMM(float(v))


def pt(x, y):
    return pcbnew.VECTOR2I(mm(ORIGIN[0] + x), mm(ORIGIN[1] + y))


def read_netlist():
    """Parts and nets from the schematic, through kicad-cli."""
    with tempfile.TemporaryDirectory() as d:
        out = pathlib.Path(d) / "n.net"
        subprocess.run([sw.KICAD_CLI, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", str(out),
                        str(HW / f"{PROJECT}.kicad_sch")], check=True, capture_output=True)
        tree = parse(out.read_text())
    parts = {}
    for c in find(find(tree, "components")[0], "comp"):
        ref = str(find(c, "ref")[0][1])
        sheet = find(c, "sheetpath")[0]
        props = {str(find(p, "name")[0][1]): (str(find(p, "value")[0][1]) if find(p, "value") else "")
                 for p in find(c, "property")}
        parts[ref] = dict(value=str(find(c, "value")[0][1]), footprint=str(find(c, "footprint")[0][1]),
                          path=str(find(sheet, "tstamps")[0][1]) + str(find(c, "tstamps")[0][1]),
                          sheet=str(find(sheet, "names")[0][1]), dnp="dnp" in props, pins={},
                          fields={str(find(f, "name")[0][1]): next((str(v) for v in f[1:] if not isinstance(v, list)), "")
                                  for f in find(find(c, "fields")[0], "field")} if find(c, "fields") else {})
    for net in find(find(tree, "nets")[0], "net"):
        name = str(find(net, "name")[0][1])
        for node in find(net, "node"):
            parts[str(find(node, "ref")[0][1])]["pins"][str(find(node, "pin")[0][1])] = name
    return parts


class Board:
    def __init__(self, width, height, thickness):
        self.w, self.h = width, height
        self.parts = read_netlist()
        self.b = pcbnew.BOARD()                    # always a fresh board: this script draws all of it
        self.b.SetCopperLayerCount(4)
        self.b.GetDesignSettings().m_TentViasFront = True       # vias covered by solder mask
        self.b.GetDesignSettings().m_TentViasBack = True
        self.b.GetDesignSettings().SetBoardThickness(mm(thickness))   # copper and dielectric, as in the stackup
        self.nets = {}
        for name in sorted({n for p in self.parts.values() for n in p["pins"].values()}):
            ni = pcbnew.NETINFO_ITEM(self.b, name); self.b.Add(ni); self.nets[name] = ni
        self.fp = {}

    # -- nets
    def net(self, name):
        """Net by exact name, or by its last part ('IFI' finds '/Baseband/IFI')."""
        if name in self.nets: return self.nets[name]
        hits = [n for n in self.nets if n.rsplit("/", 1)[-1] == name]
        assert len(hits) == 1, f"net {name}: {hits}"
        return self.nets[hits[0]]

    def net_of(self, pad):
        ref, pin = pad.split(".")
        return self.nets[self.parts[ref]["pins"][pin]]

    # -- footprints
    def place(self, ref, x, y, rot=0, pad1=None):
        """Place a part. `pad1` ('N', 'E', 'S', 'W') turns the part so that its
        pad 1 lies in that direction from its centre, instead of giving `rot`."""
        info = self.parts[ref]
        lib, name = info["footprint"].split(":")
        path = HW / "lib" / f"{lib}.pretty" if lib == PROJECT else KICAD_FOOTPRINTS / f"{lib}.pretty"
        f = pcbnew.FootprintLoad(str(path), name)
        assert f is not None, f"{ref}: footprint {info['footprint']} not found"
        f.SetFPID(pcbnew.LIB_ID(lib, name))
        f.SetReference(ref); f.SetValue(info["value"])
        f.SetPath(pcbnew.KIID_PATH(info["path"]))
        f.SetDNP(info["dnp"])
        # same fields and attributes as the symbol, so KiCad's schematic parity check stays quiet
        for key, val in info["fields"].items():
            if key != "Footprint":
                f.SetField(key, val); f.GetField(key).SetVisible(False)
        f.SetAttributes(f.GetAttributes() & ~(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES))
        # The board is too dense for designators on the silkscreen: they go on the assembly (Fab) layer.
        f.Reference().SetLayer(pcbnew.F_Fab)
        f.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.6), mm(0.6))); f.Reference().SetTextThickness(mm(0.1))
        if any(g.GetClass() == "PCB_TEXT" and "REFERENCE" in g.GetText() for g in f.GraphicalItems()):
            f.Reference().SetVisible(False)       # the footprint already prints its designator on the Fab layer
        f.SetPosition(pt(x, y))
        self.b.Add(f)
        if pad1:
            want = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}[pad1]
            for rot in (0, 90, 180, 270):
                f.SetOrientationDegrees(rot)
                p = [q for q in f.Pads() if q.GetNumber() == "1"][0].GetPosition() - f.GetPosition()
                if p.x * want[0] + p.y * want[1] > 0 and abs(p.x * want[1] - p.y * want[0]) < mm(0.4): break
            else:
                raise SystemExit(f"{ref}: no rotation puts pad 1 to the {pad1}")
        else:
            f.SetOrientationDegrees(rot)
        for pad in f.Pads():
            netname = info["pins"].get(pad.GetNumber())
            if netname in self.nets: pad.SetNet(self.nets[netname])
        self.fp[ref] = f
        return f

    def hole(self, ref, x, y):
        f = pcbnew.FootprintLoad(str(KICAD_FOOTPRINTS / "MountingHole.pretty"), "MountingHole_3.2mm_M3")
        f.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_3.2mm_M3"))
        f.SetReference(ref); f.SetValue("M3"); f.SetPosition(pt(x, y))
        f.SetAttributes(f.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_BOARD_ONLY)
        f.Reference().SetVisible(False)
        self.b.Add(f)

    def pad(self, name):
        """Centre of a pad, 'U5.3', in board millimetres."""
        ref, pin = name.split(".")
        pads = [p for p in self.fp[ref].Pads() if p.GetNumber() == pin]
        assert pads, name
        p = pads[0].GetPosition()
        return (round(pcbnew.ToMM(p.x) - ORIGIN[0], 4), round(pcbnew.ToMM(p.y) - ORIGIN[1], 4))

    def _xy(self, p):
        return self.pad(p) if isinstance(p, str) else p

    # -- copper
    def track(self, net, pts, width=0.2, layer="F"):
        """Track through the points. A point may be a pad name. `net` may be a
        pad name too, to take that pad's net."""
        ni = self.net_of(net) if "." in net and net.split(".")[0] in self.fp else self.net(net)
        pts = [self._xy(p) for p in pts]
        for a, b in zip(pts, pts[1:]):
            if a == b: continue
            t = pcbnew.PCB_TRACK(self.b)
            t.SetStart(pt(*a)); t.SetEnd(pt(*b)); t.SetWidth(mm(width)); t.SetLayer(LAYER[layer]); t.SetNet(ni)
            self.b.Add(t)
        return pts[-1]

    def via(self, net, at, size=0.6, drill=0.3):
        ni = self.net_of(net) if "." in net and net.split(".")[0] in self.fp else self.net(net)
        v = pcbnew.PCB_VIA(self.b)
        v.SetPosition(pt(*self._xy(at))); v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(F_CU, B_CU); v.SetWidth(F_CU, mm(size)); v.SetDrill(mm(drill)); v.SetNet(ni)
        self.b.Add(v)
        return self._xy(at)

    def stub_via(self, pad, dx, dy, width=0.25, size=0.6, drill=0.3):
        """Via beside a pad, joined to it by a short track: how every ground
        and supply pad reaches its plane."""
        x, y = self.pad(pad)
        end = (round(x + dx, 4), round(y + dy, 4))
        self.track(pad, [pad, end], width)
        return self.via(pad, end, size, drill)

    def poly(self, net, pts, layer="F"):
        """Filled copper polygon on a net (matching sections, tapers, stubs)."""
        s = pcbnew.PCB_SHAPE(self.b, pcbnew.SHAPE_T_POLY)
        s.SetPolyPoints([pt(x, y) for x, y in pts]); s.SetFilled(True); s.SetWidth(0)
        s.SetLayer(LAYER[layer]); s.SetNet(self.net_of(net) if "." in net else self.net(net))
        self.b.Add(s)

    def zone(self, net, layer, pts, priority=0, clearance=0.2, min_width=0.2):
        z = pcbnew.ZONE(self.b)
        z.SetLayer(LAYER[layer]); z.SetNet(self.net(net))
        o = z.Outline(); o.NewOutline()
        for x, y in pts: o.Append(pt(x, y).x, pt(x, y).y)
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)       # no thermal reliefs
        z.SetLocalClearance(mm(clearance)); z.SetMinThickness(mm(min_width))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetAssignedPriority(priority)
        z.SetZoneName(f"{net} {layer}")
        self.b.Add(z)
        return z

    def stitch(self, candidates, keep=0.45, size=0.6, drill=0.3):
        """Ground vias at those of the candidate points that are clear of all
        other copper by `keep` mm (and well clear of the RF shapes). Returns how many."""
        def near_seg(p, a, b):
            (px, py), (ax, ay), (bx, by) = p, a, b
            dx, dy = bx - ax, by - ay
            u = 0 if dx == dy == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
            return ((px - ax - u * dx) ** 2 + (py - ay - u * dy) ** 2) ** 0.5
        def xy(v): return (pcbnew.ToMM(v.x) - ORIGIN[0], pcbnew.ToMM(v.y) - ORIGIN[1])
        r, placed = size / 2, []
        boxes = []                                         # (x0, y0, x1, y1) no-go rectangles
        for f in self.b.GetFootprints():
            for pad in f.Pads():
                bb = pad.GetBoundingBox(); (x0, y0), (x1, y1) = xy(bb.GetOrigin()), xy(bb.GetEnd())
                boxes.append((x0 - keep - r, y0 - keep - r, x1 + keep + r, y1 + keep + r))
        for d in self.b.GetDrawings():
            if d.GetLayer() == F_CU:                       # the RF copper shapes: stay 1.5 mm away
                bb = d.GetBoundingBox(); (x0, y0), (x1, y1) = xy(bb.GetOrigin()), xy(bb.GetEnd())
                boxes.append((x0 - 1.5, y0 - 1.5, x1 + 1.5, y1 + 1.5))
        segs = []
        for tr in self.b.GetTracks():
            a, e = xy(tr.GetStart()), xy(tr.GetEnd())
            w = pcbnew.ToMM(tr.GetWidth(F_CU)) if tr.GetClass() == "PCB_VIA" else pcbnew.ToMM(tr.GetWidth())
            segs.append((a, e, w / 2))
        for c in candidates:
            if any(x0 <= c[0] <= x1 and y0 <= c[1] <= y1 for x0, y0, x1, y1 in boxes): continue
            if any(near_seg(c, a, e) < hw + keep + r for a, e, hw in segs): continue
            if any(((c[0] - q[0]) ** 2 + (c[1] - q[1]) ** 2) ** 0.5 < 2.0 for q in placed): continue
            self.via("GND", c, size, drill); placed.append(c)
        return len(placed)

    def outline(self, radius=0.0):
        """Board edge: a rectangle, with rounded corners if a radius is given."""
        s = pcbnew.PCB_SHAPE(self.b, pcbnew.SHAPE_T_RECT)
        s.SetStart(pt(0, 0)); s.SetEnd(pt(self.w, self.h)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
        if radius: s.SetCornerRadius(mm(radius))
        self.b.Add(s)

    def text(self, text, x, y, size=1.0, layer=pcbnew.F_SilkS):
        t = pcbnew.PCB_TEXT(self.b)
        t.SetText(text); t.SetPosition(pt(x, y)); t.SetLayer(layer)
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(size * 0.15))
        self.b.Add(t)

    # -- rules and saving
    def rules(self, classes, members):
        """Design rules and net classes. pcbnew's Python module does not save
        these, so they are written into the project file by save().
        classes: {name: (clearance, track width)}; members: {name: [net, ...]}."""
        self._rules = dict(min_clearance=0.127, min_track_width=0.127, min_via_diameter=0.4,
                           min_through_hole_diameter=0.2, min_via_annular_width=0.1,
                           min_copper_edge_clearance=0.3, min_hole_clearance=0.15, min_hole_to_hole=0.25)
        def cls(name, clearance, width, nets=()):
            return dict(name=name, clearance=clearance, track_width=width, via_diameter=0.6, via_drill=0.3,
                        microvia_diameter=0.3, microvia_drill=0.1, diff_pair_width=0.2, diff_pair_gap=0.25,
                        diff_pair_via_gap=0.25, bus_width=12, wire_width=6, line_style=0,
                        pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)",
                        nets=sorted(nets))
        self._classes = [cls("Default", 0.15, 0.2)]
        for name, (clearance, width) in classes.items():
            nets = [n for n in self.nets if any(n == m or n.rsplit("/", 1)[-1] == m for m in members[name])]
            self._classes.append(cls(name, clearance, width, nets))

    def save(self, stackup):
        pcbnew.ZONE_FILLER(self.b).Fill(self.b.Zones())
        pcbnew.SaveBoard(str(PCB), self.b, True)   # True: leave the project file to the code below
        text = PCB.read_text()
        # pcbnew's Python module cannot edit the stackup, so it is written into the file here.
        text = re.sub(r"\n\t\t\(stackup.*?\n\t\t\)\n", "\n", text, flags=re.S)
        assert "(setup" in text
        text = text.replace("(setup\n", "(setup\n" + stackup, 1)
        PCB.write_text(text)
        r = subprocess.run([sw.KICAD_CLI, "pcb", "upgrade", "--force", str(PCB)], capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit("kicad-cli could not load the board:\n" + r.stdout + r.stderr)
        pro = json.loads(PRO.read_text())
        pro.setdefault("board", {}).setdefault("design_settings", {}).setdefault("rules", {}).update(self._rules)
        pro["net_settings"] = {"classes": self._classes, "meta": {"version": 0}}
        PRO.write_text(json.dumps(pro, indent=2) + "\n")
        print("wrote", PCB.relative_to(REPO), "and the rules in", PRO.name)


def drc(parity=True):
    """Run KiCad's design rule check. Returns {'violations': [...], 'unconnected': [...], 'parity': [...]}."""
    with tempfile.TemporaryDirectory() as d:
        out = pathlib.Path(d) / "drc.json"
        cmd = [sw.KICAD_CLI, "pcb", "drc", "--format", "json", "--severity-all", "-o", str(out)]
        if parity: cmd.append("--schematic-parity")
        subprocess.run(cmd + [str(PCB)], capture_output=True, text=True)
        rep = json.loads(out.read_text())
    return {"violations": rep.get("violations", []), "unconnected": rep.get("unconnected_items", []),
            "parity": rep.get("schematic_parity", [])}
