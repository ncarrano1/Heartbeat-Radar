"""Test 02: draw a 24.125 GHz inset-fed patch antenna as an ADS layout.

Run inside the ADS Python console (Tools > Python Console) with:
    %run C:/Users/nicholascarrano/MCPtest_wrk/claude/test02_patch_layout.py

Creates a NEW cell (patch_24g, or patch_24g_2, _3 ... if that exists) in
MCPtest_lib, draws the antenna on the "cond" layer, adds a port pin, saves,
and opens the layout window. Nothing existing is modified.
Starting dimensions are textbook estimates for 10 mil RO4350B (Er 3.66);
they still need EM tuning.
"""
import traceback
from pathlib import Path

HERE = Path(r"C:/Users/nicholascarrano/MCPtest_wrk/claude")
RESULT = HERE / "test02_result.txt"
LIB = "MCPtest_lib"
lines = []


def log(*a):
    s = " ".join(str(x) for x in a)
    lines.append(s)
    print(s)


# ---- geometry in millimetres -------------------------------------------
W = 4.07      # patch width  (x), non-resonant dimension
L = 3.17      # patch length (y), resonant dimension
WF = 0.54     # 50-ohm feed line width
LF = 4.00     # feed line length below the patch
D = 1.09      # inset depth
G = 0.20      # gap each side of the feed inside the inset

xc = W / 2
x1, x2, x3, x4 = xc - WF / 2 - G, xc - WF / 2, xc + WF / 2, xc + WF / 2 + G
OUTLINE_MM = [
    (0, 0), (x1, 0), (x1, D), (x2, D), (x2, -LF), (x3, -LF),
    (x3, D), (x4, D), (x4, 0), (W, 0), (W, L), (0, L),
]
PIN_MM = (xc, -LF)

try:
    from keysight.ads import de
    from keysight.ads.de import db_uu

    design = None
    for i in range(1, 20):
        cell = "patch_24g" if i == 1 else f"patch_24g_{i}"
        try:
            design = db_uu.create_layout(f"{LIB}:{cell}:layout")
            break
        except Exception as e:  # noqa: BLE001
            log(f"could not create {cell}: {e!r}")
    if design is None:
        raise RuntimeError("could not create a new layout cell")
    log("created layout:", f"{LIB}:{cell}:layout")

    k = 1e-3 * design.meter_to_uu_factor          # mm -> layout user units
    log("mm -> user-unit factor:", k)
    try:
        log("user unit name:", design.uu_name)
    except Exception:
        pass

    def uu(p):
        return (p[0] * k, p[1] * k)

    layer = design.create_layer_id("cond")
    poly = design.add_polygon(layer, [uu(p) for p in OUTLINE_MM])
    log("polygon added:", type(poly).__name__)

    dot = design.add_dot(layer, uu(PIN_MM))
    net = design.find_or_add_net("P1")
    term = design.add_term(net, "P1")
    design.add_pin(term, dot)
    log("pin P1 added at feed end")

    design.save_design()
    log("design saved")

    try:
        win = de.app.show_design_window(design)
        log("window opened:", win is not None)
    except Exception as e:  # noqa: BLE001
        log("could not open window automatically:", repr(e))
        log("-> open it by double-clicking the cell's layout view in the ADS main window")
    log("TEST02 FINISHED")
except Exception:
    log("TEST02 FAILED")
    log(traceback.format_exc())
finally:
    RESULT.write_text("\n".join(lines), encoding="utf-8")
    print("Result written to", RESULT)
