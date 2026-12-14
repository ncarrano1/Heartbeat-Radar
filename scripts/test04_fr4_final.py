"""Test 04: draw the final RF copper of rev 0.2 for Momentum, as it is on the board.

Run inside the ADS Python console (Tools > Python Console), with the MCPtest_wrk
workspace open and rf_design.py next to this file:
    %run C:/Users/nicholascarrano/MCPtest_wrk/claude/test04_fr4_final.py

It draws two NEW layout cells in patch_lib, on the "cond" layer. Nothing existing is
modified; if a cell name is taken, _2, _3 ... is used.

    fr4_final_tx    the whole TX path: matching structure, 50 ohm line, mitred corner,
                    line up to the patch, and the patch. One pin, P1, at the chip end.
    fr4_final_pair  the TX path and the RX path together, 18 mm between the patch
                    centres, as on the board. P1 at the TX chip end, P2 at the RX one.

The geometry repeats what scripts/kicad/board.py draws, in millimetres from the chip
centre, x to the right and y up (the board file has y down). The copper starts 1.20 mm
from the chip centre, where the taper starts; the chip, its pads, the isolation stubs
and the vias are not drawn. Dimensions come from rf_design.DESIGN.

What to simulate is in docs/fr4_rf_redesign.md, check 4.
"""
import math
import sys
import traceback
from pathlib import Path

HERE = Path(r"C:/Users/nicholascarrano/MCPtest_wrk/claude")
RESULT = HERE / "test04_result.txt"
LIB = "patch_lib"          # the library with the layout layers and the substrates

# The same placement numbers as scripts/kicad/board.py.
X_LAND = 1.20              # the taper starts here, measured from the chip centre
X_PATCH = 9.0              # patch axis, either side of the chip
Y_PATCH = 4.0              # patch's near edge above the line it comes off

lines = []


def log(*a):
    s = " ".join(str(x) for x in a)
    lines.append(s)
    print(s)


def mitre_leg(rf):
    """Cut along each outer edge of the corner (Douville and James), as in board.py."""
    w, h = rf["w50"], rf["substrate"]["h"]
    return 2 * (0.52 + 0.65 * math.exp(-1.35 * w / h)) * w


def path_outline(rf, side):
    """One closed outline of a whole RF path, for TX (to the right). RX is its mirror image.

    Counter-clockwise from the chip end: under the matching structure and the line, round
    the mitred corner, up to the patch, round the patch with its inset notch, and back.
    """
    lt, w0, w1 = rf["taper"]
    h50 = rf["w50"] / 2
    p = rf["patch"]
    W, L, d, g = p["W"], p["L"], p["inset"], p["gap"]
    assert abs(p["feed"] - rf["w50"]) < 1e-9, "the patch feed and the 50 ohm line differ in width"
    leg = mitre_leg(rf)

    # Upper edge of the matching structure, chip end first.
    top = [(X_LAND, w0 / 2), (X_LAND + lt, w1 / 2)]
    x = X_LAND + lt
    for l, w in rf["match"][side]:
        if abs(top[-1][1] - w / 2) > 1e-9:
            top.append((x, w / 2))
        x += l
        top.append((x, w / 2))
    x_end = x

    xa, y0 = X_PATCH, Y_PATCH
    pts = [(px, -hy) for px, hy in top]                         # lower edge, chip end to x_end
    pts += [(x_end, -h50),
            (xa + h50 - leg, -h50), (xa + h50, -h50 + leg),     # the mitre
            (xa + h50, y0 + d), (xa + h50 + g, y0 + d), (xa + h50 + g, y0),      # right side of the notch
            (xa + W / 2, y0), (xa + W / 2, y0 + L), (xa - W / 2, y0 + L), (xa - W / 2, y0),
            (xa - h50 - g, y0), (xa - h50 - g, y0 + d), (xa - h50, y0 + d),      # left side of the notch
            (xa - h50, h50), (x_end, h50)]                      # inner corner, back along the line
    pts += list(reversed(top))                                  # upper edge, back to the chip end
    # Drop a point that repeats its neighbour (when the last section is as wide as the line).
    out = []
    for q in pts:
        q = (round(q[0], 4), round(q[1], 4))
        if not out or q != out[-1]:
            out.append(q)
    return out


def mirror(pts):
    return [(-x, y) for x, y in reversed(pts)]


def cells(rf):
    """{cell name: (list of polygons, list of (pin name, point))}"""
    tx = path_outline(rf, "TX")
    rx = mirror(path_outline(rf, "RX"))
    return {
        "fr4_final_tx": ([tx], [("P1", (X_LAND, 0.0))]),
        "fr4_final_pair": ([tx, rx], [("P1", (X_LAND, 0.0)), ("P2", (-X_LAND, 0.0))]),
    }


def main():
    sys.path.insert(0, str(HERE))
    import rf_design as rf
    d = rf.DESIGN
    log("rf_design loaded; FR-4 Er", rf.FR4["er"], "| 50 ohm", d["w50"], "mm | patch", d["patch"])
    log("mitre cut %.3f mm | patch axis %.1f mm from the chip | patch edge %.1f mm above the line"
        % (mitre_leg(d), X_PATCH, Y_PATCH))

    from keysight.ads import de
    from keysight.ads.de import db_uu

    wrk = HERE.parent
    try:
        if de.workspace_is_open():
            log("a workspace is already open; drawing into", LIB)
        else:
            de.open_workspace(str(wrk))
            log("opened workspace", wrk)
    except Exception as e:  # noqa: BLE001
        log("could not check or open the workspace:", repr(e))

    def new_layout(cell):
        for i in range(1, 20):
            name = cell if i == 1 else f"{cell}_{i}"
            try:
                return db_uu.create_layout(f"{LIB}:{name}:layout"), name
            except Exception as e:  # noqa: BLE001
                if "not open" in str(e):
                    raise RuntimeError(
                        f"{LIB} is not open. In the ADS main window use File > Open > Workspace, "
                        f"choose {wrk}, then run this script again.") from e
                log(f"could not create {name}: {e!r}")
        raise RuntimeError("could not create a layout cell for " + cell)

    for cell, (polys, pins) in cells(d).items():
        design, name = new_layout(cell)
        k = 1e-3 * design.meter_to_uu_factor          # mm -> layout user units
        uu = lambda p: (p[0] * k, p[1] * k)
        layer = design.create_layer_id("cond")
        for poly in polys:
            design.add_polygon(layer, [uu(p) for p in poly])
        for pin, at in pins:
            term = design.add_term(design.find_or_add_net(pin), pin)
            design.add_pin(term, design.add_dot(layer, uu(at)))
        design.save_design()
        xs = [p[0] for poly in polys for p in poly]
        ys = [p[1] for poly in polys for p in poly]
        log("drew %s:%s:layout | cond layer %r | %d polygon(s), %d pin(s) | x %.2f to %.2f mm, y %.2f to %.2f mm"
            % (LIB, name, layer, len(polys), len(pins), min(xs), max(xs), min(ys), max(ys)))
    log("TEST04 FINISHED")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log("TEST04 FAILED")
        log(traceback.format_exc())
    finally:
        RESULT.write_text("\n".join(lines), encoding="utf-8")
        print("Result written to", RESULT)
