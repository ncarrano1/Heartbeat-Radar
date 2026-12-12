"""Drafting aid: write a KiCad schematic sheet from Python.

This is only used to produce the first draft of a sheet. Once a sheet exists
and has been opened and edited in KiCad, the .kicad_sch file is the source of
truth. Running a sheet script then leaves the file alone and only runs its
checks on it; --force replaces the sheet with a fresh draft and discards any
edits made in KiCad.

Coordinates in the calls are in grid units of 2.54 mm (100 mil), x to the
right and y down, the same way the schematic editor shows them. Symbols are
copied out of KiCad's own libraries and the project library, so pin positions
come from the real symbols and are not typed in by hand.

After writing, the file is passed through `kicad-cli sch upgrade`, so what is
left on disk is KiCad's own formatting.
"""
import copy
import pathlib
import subprocess
import uuid

G = 2.54
REPO = pathlib.Path(__file__).resolve().parents[2]
HW = REPO / "hardware"
PROJECT = "heartbeat_radar"
PROJECT_LIB = HW / "lib" / "heartbeat_radar.kicad_sym"
KICAD_CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
KICAD_SYMBOLS = pathlib.Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols")

# Fixed identifiers, so that re-drafting a sheet does not change every UUID.
ROOT_UUID = "fe5ae7b3-88fd-4abb-8307-033035c9674b"
NAMESPACE = uuid.UUID("6f6e0c1e-3f0a-4b3b-9c57-2f5d7c1b2a10")
SHEETS = {  # name: (file, page, title)
    "power": ("power.kicad_sch", 2, "Power"),
    "radar": ("radar.kicad_sch", 3, "Radar"),
    "baseband": ("baseband.kicad_sch", 4, "Baseband"),
    "mcu": ("mcu.kicad_sch", 5, "Microcontroller"),
}


def sheet_symbol_uuid(name):
    return str(uuid.uuid5(NAMESPACE, "sheet-symbol/" + name))


# ---- s-expressions -----------------------------------------------------------
class Q(str):
    """A string that is written back with quotes."""


def parse(text):
    out, stack, i, n = None, [], 0, len(text)
    while i < n:
        c = text[i]
        if c == "(":
            stack.append([]); i += 1
        elif c == ")":
            done = stack.pop(); i += 1
            if stack: stack[-1].append(done)
            else: out = done
        elif c == '"':
            j = i + 1; s = ""
            while text[j] != '"':
                if text[j] == "\\": s += text[j]; j += 1
                s += text[j]; j += 1
            stack[-1].append(Q(s)); i = j + 1
        elif c.isspace():
            i += 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in "()": j += 1
            stack[-1].append(text[i:j]); i = j
    return out


def dump(node, ind=0):
    if isinstance(node, Q): return '"' + str(node) + '"'
    if isinstance(node, str): return node
    if not any(isinstance(c, list) for c in node):
        return "(" + " ".join(dump(c) for c in node) + ")"
    t = "\t" * (ind + 1)
    head = " ".join(dump(c) for c in node if not isinstance(c, list))
    return "(" + head + "".join("\n" + t + dump(c, ind + 1) for c in node if isinstance(c, list)) + "\n" + "\t" * ind + ")"


def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def num(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def mm(gu):
    return num(round(gu * G, 4))


# ---- symbol libraries --------------------------------------------------------
_libs = {}


def _library(name):
    if name not in _libs:
        path = PROJECT_LIB if name == PROJECT else KICAD_SYMBOLS / f"{name}.kicad_sym"
        _libs[name] = {s[1]: s for s in find(parse(path.read_text()), "symbol")}
    return _libs[name]


def lib_symbol(lib_id):
    """The symbol as KiCad embeds it in a schematic: named 'Lib:Name', and with
    a derived symbol ('extends') merged into its parent."""
    libname, name = lib_id.split(":")
    lib = _library(libname)
    sym = copy.deepcopy(lib[name])
    ext = find(sym, "extends")
    if ext:
        base = copy.deepcopy(lib[str(ext[0][1])])
        base_name = str(base[1])
        own = find(sym, "property")
        merged, placed = ["symbol", Q(name)], False
        for c in base[2:]:
            if isinstance(c, list) and c[0] == "property":
                if not placed: merged.extend(own); placed = True
            elif isinstance(c, list) and c[0] == "symbol":
                c[1] = Q(name + str(c[1])[len(base_name):]); merged.append(c)
            else:
                merged.append(c)
        sym = merged
    sym[1] = Q(lib_id)
    return sym


def lib_pins(sym, unit=1):
    """Pins of one unit. Sub-symbols are named Name_<unit>_<style>; unit 0 is shared by all units."""
    pins = []
    for sub in find(sym, "symbol"):
        if int(str(sub[1]).rsplit("_", 2)[1]) not in (0, unit): continue
        for p in find(sub, "pin"):
            at = find(p, "at")[0]
            pins.append(dict(number=str(find(p, "number")[0][1]), name=str(find(p, "name")[0][1]),
                             type=p[1], x=float(at[1]), y=float(at[2])))
    return pins


def transform(x, y, rot):
    """Symbol coordinates (y up) to an offset on the sheet (y down)."""
    return {0: (x, -y), 90: (-y, -x), 180: (-x, y), 270: (y, x)}[rot]


# ---- a sheet -----------------------------------------------------------------
class Sheet:
    def __init__(self, name, paper="A4", rev="0.1", comment=""):
        self.name = name
        self.is_root = name == "root"
        self.file = HW / (f"{PROJECT}.kicad_sch" if self.is_root else SHEETS[name][0])
        self.title = "Heartbeat Radar" if self.is_root else SHEETS[name][2]
        self.uuid = ROOT_UUID if self.is_root else str(uuid.uuid5(NAMESPACE, "sheet-file/" + name))
        self.path = "/" + ROOT_UUID + ("" if self.is_root else "/" + sheet_symbol_uuid(name))
        self.paper, self.rev, self.comment = paper, rev, comment
        self.libsyms, self.items, self.segments, self.pin_points = {}, [], [], []
        self.counter = {"#PWR": 0, "#FLG": 0}
        self.sheet_pins = {}                       # (x, y): "Sheet/PIN", root sheet only
        self._n = 0

    def uid(self, key=None):
        self._n += 1
        return Q(str(uuid.uuid5(NAMESPACE, f"{self.name}/{key or self._n}")))

    # -- symbols
    def sym(self, lib_id, ref, value=None, at=(0, 0), rot=0, footprint=None, fields=None,
            ref_at=None, val_at=None, justify=None, hide_value=False, dnp=False, unit=1):
        """Place a symbol. Returns {pin number: (x, y)} in grid units.
        ref_at and val_at are offsets in mm from the symbol origin for
        horizontal text; without them the library's own positions are used."""
        if lib_id not in self.libsyms:
            self.libsyms[lib_id] = lib_symbol(lib_id)
        lsym = self.libsyms[lib_id]
        x0, y0 = at
        node = ["symbol", ["lib_id", Q(lib_id)], ["at", mm(x0), mm(y0), str(rot)], ["unit", str(unit)],
                ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"],
                ["dnp", "yes" if dnp else "no"], ["uuid", self.uid(f"sym/{ref}" + (f"/{unit}" if unit > 1 else ""))]]
        overrides = {"Reference": ref, "Value": value, "Footprint": footprint}
        placement = {"Reference": ref_at, "Value": val_at}
        for p in find(lsym, "property"):
            key = str(p[1])
            if key.startswith("ki_"): continue
            val = overrides.get(key)
            val = str(p[2]) if val is None else val
            pat = find(p, "at")[0]
            eff = copy.deepcopy(find(p, "effects")[0])
            if placement.get(key) is not None:
                dx, dy = placement[key]
                px, py, ang = x0 * G + dx, y0 * G + dy, (0 - rot) % 180
                eff = ["effects", ["font", ["size", "1.27", "1.27"]]]
                if justify: eff.append(["justify", justify])
            else:
                dx, dy = transform(float(pat[1]), float(pat[2]), rot)
                px, py, ang = x0 * G + dx, y0 * G + dy, int(float(pat[3]))
            prop = ["property", Q(key), Q(val), ["at", num(px), num(py), str(ang)]]
            if find(p, "hide") or (key == "Value" and hide_value): prop.append(["hide", "yes"])
            prop.append(eff)
            node.append(prop)
        for k, v in (fields or {}).items():
            node.append(["property", Q(k), Q(v), ["at", mm(x0), mm(y0), "0"], ["hide", "yes"],
                         ["effects", ["font", ["size", "1.27", "1.27"]]]])
        pins = {}
        for p in lib_pins(lsym, unit):
            dx, dy = transform(p["x"], p["y"], rot)
            pt = (round(x0 + dx / G, 4), round(y0 + dy / G, 4))
            pins[p["number"]] = pt
            self.pin_points.append(pt)
            node.append(["pin", Q(p["number"]), ["uuid", self.uid(f"pin/{ref}/{p['number']}")]])
        node.append(["instances", ["project", Q(PROJECT),
                    ["path", Q(self.path), ["reference", Q(ref)], ["unit", str(unit)]]]])
        self.items.append(node)
        return pins

    def power(self, name, at, rot=0, lib="power"):
        prefix = "#FLG" if name == "PWR_FLAG" else "#PWR"
        self.counter[prefix] += 1
        ref = f"{prefix}{self.sheet_number():d}{self.counter[prefix]:02d}"
        return self.sym(f"{lib}:{name}", ref, name, at, rot)

    def sheet_number(self):
        return 1 if self.is_root else SHEETS[self.name][1]

    # -- wires and labels
    def wire(self, *pts):
        for a, b in zip(pts, pts[1:]):
            assert a[0] == b[0] or a[1] == b[1], f"wire {a} to {b} is not horizontal or vertical"
            if a != b: self.segments.append((tuple(a), tuple(b)))

    def label(self, text, at, rot=0, justify="left bottom"):
        self.items.append(["label", Q(text), ["at", mm(at[0]), mm(at[1]), str(rot)],
                           ["effects", ["font", ["size", "1.27", "1.27"]], ["justify"] + justify.split()],
                           ["uuid", self.uid()]])

    def hlabel(self, text, at, shape="bidirectional", rot=0):
        just = {0: "left", 180: "right", 90: "left", 270: "right"}[rot]
        self.items.append(["hierarchical_label", Q(text), ["shape", shape],
                           ["at", mm(at[0]), mm(at[1]), str(rot)],
                           ["effects", ["font", ["size", "1.27", "1.27"]], ["justify", just]],
                           ["uuid", self.uid("hlabel/" + text)]])
        self.pin_points.append(tuple(at))

    def nc(self, at):
        self.items.append(["no_connect", ["at", mm(at[0]), mm(at[1])], ["uuid", self.uid()]])

    def text(self, text, at, size=1.27, bold=False):
        font = ["font", ["size", num(size), num(size)]]
        if bold: font.append(["bold", "yes"])
        self.items.append(["text", Q(text.replace("\n", "\\n")), ["exclude_from_sim", "no"],
                           ["at", mm(at[0]), mm(at[1]), "0"],
                           ["effects", font, ["justify", "left", "bottom"]], ["uuid", self.uid()]])

    def subsheet(self, name, at, size, pins):
        """Sheet symbol on the root. pins: [(name, shape, side, offset_down)]."""
        fname, page, title = SHEETS[name]
        x, y = at; w, h = size
        node = ["sheet", ["at", mm(x), mm(y)], ["size", mm(w), mm(h)],
                ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"], ["dnp", "no"],
                ["stroke", ["width", "0.1524"], ["type", "solid"]], ["fill", ["color", "0", "0", "0", "0.0000"]],
                ["uuid", Q(sheet_symbol_uuid(name))],
                ["property", Q("Sheetname"), Q(title), ["at", mm(x), num(y * G - 0.7), "0"],
                 ["effects", ["font", ["size", "1.27", "1.27"]], ["justify", "left", "bottom"]]],
                ["property", Q("Sheetfile"), Q(fname), ["at", mm(x), num((y + h) * G + 0.7), "0"],
                 ["effects", ["font", ["size", "1.27", "1.27"]], ["justify", "left", "top"]]]]
        pts = {}
        for pname, shape, side, off in pins:
            px, ang, just = (x + w, 0, "right") if side == "right" else (x, 180, "left")
            node.append(["pin", Q(pname), shape, ["at", mm(px), mm(y + off), str(ang)],
                         ["uuid", self.uid(f"sheetpin/{name}/{pname}")],
                         ["effects", ["font", ["size", "1.27", "1.27"]], ["justify", just]]])
            pts[pname] = (px, y + off)
            self.pin_points.append(pts[pname])
            self.sheet_pins[pts[pname]] = f"{title}/{pname}"
        node.append(["instances", ["project", Q(PROJECT), ["path", Q("/" + ROOT_UUID), ["page", Q(str(page))]]]])
        self.items.append(node)
        return pts

    # -- output
    def _wires_and_junctions(self):
        ends = {p for s in self.segments for p in s} | set(self.pin_points)
        segs = []
        for a, b in self.segments:
            inside = [p for p in ends if p != a and p != b and
                      min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and
                      min(a[1], b[1]) <= p[1] <= max(a[1], b[1])]
            chain = sorted({a, b, *inside}, key=lambda p: (p[0] - a[0]) ** 2 + (p[1] - a[1]) ** 2)
            segs += list(zip(chain, chain[1:]))
        out = []
        for i, (a, b) in enumerate(segs):
            out.append(["wire", ["pts", ["xy", mm(a[0]), mm(a[1])], ["xy", mm(b[0]), mm(b[1])]],
                        ["stroke", ["width", "0"], ["type", "default"]], ["uuid", self.uid(f"wire/{i}")]])
        degree = {}
        for s in segs:
            for p in s: degree[p] = degree.get(p, 0) + 1
        for p in self.pin_points:
            if p in degree: degree[p] += 1
        for i, p in enumerate(sorted(p for p, d in degree.items() if d >= 3)):
            out.append(["junction", ["at", mm(p[0]), mm(p[1])], ["diameter", "0"],
                        ["color", "0", "0", "0", "0"], ["uuid", self.uid(f"junction/{i}")]])
        return out

    def write(self, force=False):
        if self.file.exists() and not force and not self.is_root:
            # The sheet may have been edited in KiCad since it was drafted. Leave it
            # alone; the caller goes on to check the file that is there.
            print(f"{self.file.name} exists and was left as it is (use --force for a fresh draft)")
            return
        tb = ["title_block", ["title", Q(self.title)], ["rev", Q(self.rev)]]
        if self.comment: tb.append(["comment", "1", Q(self.comment)])
        doc = ["kicad_sch", ["version", "20260306"], ["generator", Q("eeschema")], ["generator_version", Q("10.0")],
               ["uuid", Q(self.uuid)], ["paper", Q(self.paper)], tb,
               ["lib_symbols"] + list(self.libsyms.values())]
        doc += self._wires_and_junctions() + self.items
        if self.is_root:
            doc.append(["sheet_instances", ["path", Q("/"), ["page", Q("1")]]])
        self.file.write_text(dump(doc) + "\n")
        r = subprocess.run([KICAD_CLI, "sch", "upgrade", "--force", str(self.file)], capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit("kicad-cli could not load the sheet:\n" + r.stdout + r.stderr)
        print("wrote", self.file.relative_to(REPO))
        if self.is_root:
            # KiCad's ERC lists unconnected sheet pins for one sheet only, so count them here.
            wired = {p for seg in self.segments for p in seg}
            open_pins = [n for pt, n in self.sheet_pins.items() if pt not in wired]
            print(f"sheet pins with nothing wired to them on the root: {len(open_pins)}"
                  + (": " + ", ".join(open_pins) if open_pins else ""))


# ---- netlist check -----------------------------------------------------------
def netlist():
    """Nets of the whole project as {net name: {'REF.pin', ...}}, from kicad-cli."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        out = pathlib.Path(d) / "net.xml"
        subprocess.run([KICAD_CLI, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", str(out),
                        str(HW / f"{PROJECT}.kicad_sch")], capture_output=True, text=True, check=True)
        tree = parse(out.read_text())
    nets = {}
    for net in find(find(tree, "nets")[0], "net"):
        name = str(find(net, "name")[0][1])
        nets[name] = {f"{find(n, 'ref')[0][1]}.{find(n, 'pin')[0][1]}" for n in find(net, "node")}
    return nets


def check_nets(expected):
    """Compare the exported netlist with {net: 'R1.1 C2.2 ...'} for one sheet.
    Only pins of the parts named in `expected` are compared, so a net that
    continues on another sheet (a rail, ground, a signal) is checked for this
    sheet's pins alone. A signal that crosses sheets is named after whichever
    sheet KiCad picks, so '/Radar/IFI' and '/Baseband/IFI' count as the same
    name. Returns a list of problems."""
    def base(name):
        return name.rsplit("/", 1)[-1] if name.startswith("/") else name
    got, problems = netlist(), []
    refs = {pin.split(".")[0] for pins in expected.values() for pin in pins.split()}
    mine = {}
    for name, pins in got.items():
        own = {p for p in pins if p.split(".")[0] in refs}
        if own: mine.setdefault(base(name), set()).update(own)
    want_all = {base(name): set(pins.split()) for name, pins in expected.items()}
    for name, want in want_all.items():
        have = mine.get(name)
        if have is None:
            match = [n for n, p in mine.items() if p == want]
            problems.append(f"net {name}: not found" + (f" (same pins are on net {match[0]})" if match else ""))
        elif have != want:
            problems.append(f"net {name}: missing {sorted(want - have)}, unexpected {sorted(have - want)}")
    for name, pins in mine.items():
        if name not in want_all and not name.startswith("unconnected-"):
            problems.append(f"net {name} is not in the expected list: {sorted(pins)}")
    return problems
